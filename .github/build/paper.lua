-- paper.lua — the pandoc filter every post goes through.
--
--   headings      shifted so the top level in the file is <h2>
--   contents      the list of headings beside a post
--   numbers       on the headings and in that list, only in a post with
--                 `number-sections: true`
--   footnotes     become sidenotes
--   screenshots   only in a post with `screenshots: true`: every image alone
--                 in a paragraph is a figure, held to a modest height by the
--                 stylesheet, and links to itself so it opens full size
--   algorithms    a ```algorithm block is pseudocode, one step to a line
--   flame graphs, rooflines, results   a ```flame, ```roofline or ```results block is a figure written as a list
--   small programs   an image ending in .html is put in the page as it is, as a figure;
--                 so is a `hero:` ending in .html, at the top of the post
--   figures, tables, algorithms and labelled $$ equations are numbered
--   @fig:x  @tbl:x  @alg:x  @eq:x  @sec:heading-id   become links to them
--   [@key]        citations, from the post's `bibliography:` file

local labels = {} -- "fig:x" -> { text = "Figure 1", id = "fig:x" }

-- A caption gets "Figure 1:" in front; the number is remembered under its id.
local function number_caption(el, id, name)
  if id ~= "" then labels[id] = { text = name, id = id } end
  local first = el.caption.long[1]
  first.content:insert(1, pandoc.Space())
  first.content:insert(1, pandoc.Strong(name .. ":"))
  return el
end

-- Takes a "{#tbl:x}" off the end of a caption and returns the id in it.
local function take_label(text)
  local last = text[#text]
  local id = last and last.t == "Str" and last.text:match("^{#([%w:_-]+)}$")
  if not id then return nil end
  text:remove()
  if #text > 0 and text[#text].t == "Space" then text:remove() end
  return id
end

-- The post's footnotes, "x" -> "[^x]: ...". Pandoc does not look inside a code
-- block, so a [^x] on a line of an algorithm has to be matched to its note here.
local footnotes
local function read_footnotes()
  footnotes = {}
  local file = io.open(PANDOC_STATE.input_files[1] or "")
  if not file then return end
  local key, blank
  for line in file:lines() do
    line = line:gsub("\r$", "")
    local new = line:match("^%[%^([^%]]+)%]:")
    if new then
      key, blank = new, false
      footnotes[key] = line
    elseif key and (line == "" or line:match("^%s") or not blank) then
      footnotes[key] = footnotes[key] .. "\n" .. line
      blank = line:match("^%s*$") ~= nil
    else
      key = nil
    end
  end
  file:close()
end

-- Math on a line of an algorithm needs no dollar signs. plain_math finds it and
-- puts them in: single letters with their subscripts (X, h_i, x^2), \commands,
-- and the symbols below. Longer words, such as SelectSeed, are left alone.
local symbols = { -- what is typed, what it becomes, longest first
  { "...", "\\ldots" }, { "<-", "\\gets" }, { "->", "\\to" }, { "<=", "\\le" }, { ">=", "\\ge" },
  { "!=", "\\ne" }, { "==", "\\mathrel{==}" }, { ":=", ":=" }, { "..", "\\ldots" },
  { "<", "<" }, { ">", ">" }, { "=", "=" }, { "*", "\\cdot" }, { "+", "+" }, { "-", "-" }, { "/", "/" },
}
local brackets = { ["("] = "(", [")"] = ")", ["["] = "[", ["]"] = "]", ["{"] = "\\{", ["}"] = "\\}", ["|"] = "|", [","] = "," }
local weak = { ["+"] = true, ["-"] = true, ["/"] = true, [".."] = true, ["..."] = true } -- also punctuation, so math only beside math

-- The subscripts and superscripts at a place in a line: as typed, and in TeX.
local function scripts(line, at)
  local src, tex = "", ""
  while true do
    local mark, body = line:match("^([_^])(%b{})", at + #src)
    if not mark then mark, body = line:match("^([_^])(\\%a+)", at + #src) end
    if not mark then mark, body = line:match("^([_^])(%w+)", at + #src) end
    if not mark then return src, tex end
    src = src .. mark .. body
    if body:match("^%a%a%a+$") or body == "in" then body = "{\\mathrm{" .. body .. "}}" -- x_max, x_in
    elseif body:sub(1, 1) ~= "{" then body = "{" .. body .. "}" end
    tex = tex .. mark .. body
  end
end

-- Splits a line into tokens. One with `tex` can be part of a formula.
local function tokens(line)
  local out, at = pandoc.List(), 1
  local function take(pattern) return line:match("^" .. pattern, at) end
  local function add(src, kind, tex)
    out:insert { src = src, kind = kind, tex = tex }
    at = at + #src
  end
  while at <= #line do
    local before = at == 1 and " " or line:sub(at - 1, at - 1)
    local s = take("%s+")
    if s then add(s, "space") goto next end
    s = take("%$%S%$") or take("%$%S[^$]-%S%$")
    if s then add(s, "atom", s:sub(2, -2)) goto next end
    -- markdown that is not to be touched: code, notes, links, addresses, citations, emphasis, e.g.
    s = take("`[^`]*`") or take("%[%^[^%]]+%]") or take("%[[^%]]*%]%([^%s)]*[/#.][^%s)]*%)") or take("%[@[^%]]+%]")
      or take("%a+://%S+") or take("@%a[%w:_-]*") or take("//") or take("%a%.%a%.")
      or (before:match("[%s(]") and (take("%*%*%S[^*]*%*%*") or take("%*[^%s*][^*]*%*")))
    if s then add(s, "text") goto next end
    s = take("\\%a+")
    if s then
      while true do -- its arguments
        local more = line:match("^%b{}", at + #s) or (line:sub(at + #s, at + #s) == "[" and line:match("^%b[]%b{}", at + #s))
        if not more then break end
        s = s .. more
      end
      local src, tex = scripts(line, at + #s)
      add(s .. src, "command", s .. tex)
      goto next
    end
    s = take("\\.")
    if s then add(s, "text") goto next end
    if take("%$") then
      out:insert { src = "\\$", kind = "text" }
      at = at + 1
      goto next
    end
    s = take("%d+%.?%d+") or take("%d+")
    if s then
      local unit = line:match("^%a%a+", at + #s) -- 32kb
      if unit then add(s .. unit, "text") else add(s, "number", s) end
      goto next
    end
    s = take("[%a\128-\255][%w\128-\255]*")
    if s and #s == 1 and (before == "'" or line:match("^'%a%a", at + 1)) then -- x's, d'accord
      add(s, "word")
      goto next
    elseif s and #s == 1 then
      local src, tex = scripts(line, at + 1)
      src, tex = s .. src, s .. tex
      local prime = line:match("^'+", at + #src)
      if prime and not line:match("^%a", at + #src + #prime) then src, tex = src .. prime, tex .. prime end
      add(src, "letter", tex)
      s = take("%-%a%a+") -- the rest of "i-th"
      if s then add(s, "text") end
      goto next
    elseif s then
      while true do -- the rest of "non-null", "don't", "total_area"
        local more = line:match("^[-'_][%w\128-\255]+", at + #s)
        if not more then break end
        s = s .. more
      end
      add(s, "word")
      goto next
    end
    local src, tex = scripts(line, at) -- (X + 1)^2
    if src ~= "" and (before:match("[%)%]}|]")) then add(src, "command", tex) goto next end
    for _, symbol in ipairs(symbols) do
      if line:sub(at, at + #symbol[1] - 1) == symbol[1] then
        add(symbol[1], "symbol", symbol[2])
        goto next
      end
    end
    s = line:sub(at, at)
    add(s, brackets[s] and "bracket" or "text", brackets[s])
    ::next::
  end
  return out
end

local after_variable = pandoc.List { "then", "do", "and", "or", "to", "in", "is", "by" }

local function plain_math(line)
  local all = tokens(line)
  -- "a" and "I" with a word after them are English
  for i, t in ipairs(all) do
    local space, word = all[i + 1], all[i + 2]
    if (t.src == "a" or t.src == "I") and space and space.kind == "space" and word
      and (word.kind == "word" and not after_variable:includes(word.src) or word.kind == "letter" or word.kind == "text" and word.src ~= "//") then
      t.kind, t.tex = "word", nil
    end
  end

  local out, i = {}, 1
  local function write(from, to)
    for k = from, to do out[#out + 1] = all[k].src end
  end
  while i <= #all do
    if not all[i].tex then
      write(i, i)
      i = i + 1
    else
      -- the longest run of math from here
      local first, last = i, i
      for k = i + 1, #all do
        if all[k].tex then last = k elseif all[k].kind ~= "space" then break end
      end
      i = last + 1
      -- less the commas and unmatched brackets at its ends, which belong to the sentence
      local from, to = first, last
      local function depth()
        local n = 0
        for k = from, to do n = n + (all[k].src:match("^[(%[{]$") and 1 or all[k].src:match("^[)%]}]$") and -1 or 0) end
        return n
      end
      local function loose(k, open)
        return all[k].kind == "space" or all[k].src == ","
          or all[k].src:match(open and "^[(%[{]$" or "^[)%]}]$") and (open and depth() > 0 or not open and depth() < 0)
      end
      while from <= to and loose(from, true) do from = from + 1 end
      while to >= from and loose(to, false) do to = to - 1 end

      local certain, number, sign = false, false, false
      for k = from, to do
        local t = all[k]
        if t.kind == "number" then number = true
        elseif t.kind == "symbol" and weak[t.src] then sign = true
        elseif t.kind ~= "space" and t.kind ~= "bracket" then certain = true end
      end
      if certain or number and sign then
        write(first, from - 1)
        local tex = {}
        for k = from, to do
          local t, b = all[k], all[k - 1]
          if t.kind == "space" then
            local next = all[k + 1]
            local plain = { atom = true, letter = true, number = true }
            tex[#tex + 1] = plain[b.kind] and plain[next.kind] and not b.tex:match("\\%a+$") and "\\ " or " "
          else
            -- a + or a · with nothing on one side of it loses its space there
            local sum = t.kind == "symbol" and (t.src == "+" or t.src == "-" or t.src == "*") and from < to
            if k > from and b.tex and b.tex:match("\\%a+$") then tex[#tex + 1] = " " end -- \cdot Y, not \cdotY
            tex[#tex + 1] = (sum and k == to and "\\:" or "") .. t.tex .. (sum and k == from and all[k + 1].kind == "space" and "\\:" or "")
          end
        end
        out[#out + 1] = "$" .. table.concat(tex) .. "$"
        write(to + 1, last)
      else
        write(first, last)
      end
    end
  end
  return table.concat(out)
end

local opens = pandoc.List { "if", "else", "for", "while", "repeat", "until", "return" }
local joins = pandoc.List { "then", "do" }

-- One line of an algorithm: markdown, with its control words in bold and
-- anything after a // set as a comment.
local function read_line(line)
  local notes = ""
  for key in line:gmatch("%[%^([^%]]+)%]") do
    if footnotes[key] then notes = notes .. "\n\n" .. footnotes[key] end
  end
  -- the x keeps a line that starts with, say, a dash from being read as a list
  local text = pandoc.read("x " .. plain_math(line) .. notes, "markdown").blocks[1].content
  text:remove(1)
  text:remove(1)

  local out, comment, control, bold = pandoc.List(), nil, false, 0
  for i, el in ipairs(text) do
    local word = el.t == "Str" and el.text or ""
    if not comment and word == "//" then
      comment = pandoc.List()
    end
    if i == 1 then control = opens:includes(word) end
    if comment then
      comment:insert(el)
    elseif i == 1 and (control or word:lower() == "input:" or word:lower() == "output:")
      or control and joins:includes(word)
      or control and opens:includes(word) and bold == i - 2 then -- else if, then return
      out:insert(pandoc.Strong(el))
      bold = i
    else
      out:insert(el)
    end
  end
  if comment then out:insert(pandoc.Span(comment, { class = "comment" })) end
  return out
end

-- An algorithm: input: and output: lines, then the numbered steps. Indenting a
-- line nests it, and a blank line leaves a gap.
local function algorithm(code, caption, id)
  if not footnotes then read_footnotes() end
  local head, steps, indents, gap = pandoc.List(), pandoc.List(), { 0 }, false
  for line in (code .. "\n"):gmatch("(.-)\n") do
    local indent, text = line:match("^(%s*)(.-)%s*$")
    local label = text:lower()
    if text == "" then
      gap = #steps > 0
    elseif #steps == 0 and (label:match("^input:") or label:match("^output:")) then
      if #head > 0 then head:insert(pandoc.LineBreak()) end
      head:extend(read_line(text))
    else
      while #indents > 1 and indents[#indents] > #indent do table.remove(indents) end
      if #indent > indents[#indents] then table.insert(indents, #indent) end
      local step = pandoc.List { pandoc.RawInline("html", string.format(
        '<li%s style="--depth: %d">', gap and ' class="gap"' or "", #indents - 1)) }
      step:extend(read_line(text))
      step:insert(pandoc.RawInline("html", "</li>"))
      steps:insert(pandoc.Plain(step))
      gap = false
    end
  end

  local html = function(s) return pandoc.RawBlock("html", s) end
  local out = pandoc.List { html('<figure class="algorithm"' .. (id and ' id="' .. id .. '"' or "") .. ">") }
  if caption then out:extend { html("<figcaption>"), pandoc.Plain(caption), html("</figcaption>") } end
  out:insert(html("<div>"))
  if #head > 0 then out:insert(pandoc.Para(head)) end
  out:insert(html("<ol>"))
  out:extend(steps)
  out:insert(html("</ol></div></figure>"))
  return out
end

-- A ```flame block becomes a flame graph. A line is "name 8.4 ms: what it does"; one that is
-- indented runs inside the line above it, and a **name** in bold is the one to look at.
-- A line without a time takes as long as what is inside it. A long list can be a file of its own,
-- name.flame, that goes in the post like an image. Past 100 boxes the rows are thinner.
local function flame(code)
  local all, open = {}, {}
  for line in (code .. "\n"):gmatch("(.-)\n") do
    local indent, text = line:match("^(%s*)(.-)%s*$")
    if text ~= "" then
      while #open > 0 and open[#open].indent >= #indent do table.remove(open) end
      local head, note = text:match("^(.-):%s+(.*)$")
      head = head or text:gsub(":$", "")
      local name, time, unit = head:match("^(.-)%s+([%d.]+)%s*(%S*)$")
      local step = { indent = #indent, note = note or "", time = tonumber(time), written = time, unit = unit, parent = open[#open], up = #open, inside = 0 }
      step.name = (name or head):gsub("^%*%*(.*)%*%*$", function(bold) step.key = true return bold end)
      step.within = step.parent and (step.parent.key or step.parent.within)
      table.insert(all, step)
      table.insert(open, step)
    end
  end
  if #all == 0 then error("a flame block is empty") end
  for i = #all, 1, -1 do -- add up from the inside out
    local step = all[i]
    step.time = step.time or step.inside
    if step.inside > step.time * 1.01 then -- a little over is only rounding
      error(("flame: `%s` takes %g, but what is inside it adds up to %g"):format(step.name, step.time, step.inside))
    end
    if step.parent then step.parent.inside = step.parent.inside + step.time end
    all.unit = step.unit ~= "" and step.unit or all.unit
  end

  local safe = function(s) return (s:gsub("&", "&amp;"):gsub("<", "&lt;"):gsub('"', "&quot;")) end
  local boxes, notes, rows, total, stop = "", "", 0, 0, 0
  for _, step in ipairs(all) do if not step.parent then total = total + step.time end end
  for _, step in ipairs(all) do
    local from = step.parent and step.parent.next or stop
    if step.parent then step.parent.next = from + step.time else stop = from + step.time end
    step.next, rows = from, math.max(rows, step.up + 1)
    local name, took = safe(step.name), (step.written or ("%g"):format(step.time)) .. (all.unit and " " .. all.unit or "")
    boxes = boxes .. ('<span data-step="%s"%s tabindex="0" style="--up: %d; left: %.3f%%; width: %.3f%%"><b>%s</b> <i>%s</i></span>'):format(
      name, step.key and ' class="key"' or step.within and ' class="within"' or "", step.up, 100 * from / total, 100 * step.time / total, name, took)
    notes = notes .. ('<span data-step="%s"><b>%s</b> %s%s%s</span>'):format(name, name, took,
      step.time >= total and "" or step.time < total / 100 and ", under 1% of the time" or (", %.0f%% of the time"):format(100 * step.time / total), step.note ~= "" and ". " .. safe(step.note) or "")
  end
  return pandoc.RawBlock("html", ('<div class="boxes%s" style="--rows: %d">%s</div>\n<p class="note"><span class="hint">hover over a box, or tap it, to see what it does</span>%s</p>'):format(#all > 100 and " dense" or "", rows, boxes, notes))
end

-- A ```roofline block becomes a roofline. "memory 1 TB/s" and "math units 80 TFLOP/s" are the roof;
-- a kernel is "name 0.21 at 0.25: what it does", its speed and then its flop per byte. With .bars there
-- is a row of boxes saying how much of the roof each reaches; with .steps the kernels are versions of one,
-- gone through in order. .color fills in the two parts under the roof. Lines of # + and . under a step
-- draw a little matrix: blue, pale and empty.
local prefix = { K = 1e3, M = 1e6, G = 1e9, T = 1e12, P = 1e15 }
local function roofline(code, classes)
  local steps, bars, color = classes:includes("steps"), classes:includes("bars"), classes:includes("color")
  local all, memory, math_units = pandoc.List(), nil, nil
  for line in (code .. "\n"):gmatch("(.-)\n") do
    local text = line:match("^%s*(.-)%s*$")
    local head, note = text:match("^(.-):%s+(.*)$")
    head = head or text:gsub(":$", "")
    local name, speed, x = head:match("^(.-)%s+([%d.]+)%s*[^%s%d]*%s+at%s+([%d.]+)")
    local label, size, unit = head:match("^(.-)%s+([%d.]+)%s*(%S+)$")
    if #all > 0 and text:match("^[#+.]+$") then
      table.insert(all[#all].cells, text)
    elseif name then
      all:insert { name = name, y = tonumber(speed), x = tonumber(x), note = note or "", cells = {} }
    elseif label then
      local part = { label = label .. ", " .. size .. " " .. unit, size = tonumber(size) * (prefix[unit:sub(1, 1)] or 1), unit = unit, scale = prefix[unit:sub(1, 1)] or 1 }
      if unit:match("FLOP") then math_units = part else memory = part end
    elseif text ~= "" then
      error("roofline: cannot read `" .. text .. "`")
    end
  end
  if not (memory and math_units and #all > 0) then
    error("a roofline needs its memory (in B/s), its math units (in FLOP/s) and at least one kernel")
  end
  local peak, slope = math_units.size / math_units.scale, memory.size / math_units.scale
  local ridge = peak / slope
  local reach = function(k) return math.min(slope * k.x, peak) end

  -- the plot is 600 by 352, a factor of ten is the same length all along an axis, and the roof is at the top
  local log = function(v) return math.log(v, 10) end
  local x0, x1, y0 = math.floor(log(all[1].x)), math.floor(log(ridge)) + 1, log(all[1].y)
  for _, k in ipairs(all) do
    if k.y > reach(k) * 1.001 then error(("roofline: `%s` is above the roof"):format(k.name)) end
    x0, x1, y0 = math.min(x0, math.floor(log(k.x))), math.max(x1, math.ceil(log(k.x))), math.min(y0, log(k.y))
  end
  y0 = math.floor(math.min(y0, log(slope) + x0))
  local left, right, top, floor = 40, 594, 44, 308
  local X = function(v) return left + (log(v) - x0) / (x1 - x0) * (right - left) end
  local Y = function(v) return floor - (log(v) - y0) / (log(peak) - y0) * (floor - top) end
  local safe = function(t) return (t:gsub("&", "&amp;"):gsub("<", "&lt;"):gsub('"', "&quot;")) end
  local out = {}
  local function add(form, ...) out[#out + 1] = select("#", ...) > 0 and form:format(...) or form end
  local function words(x, y, text, class, anchor)
    add('<text x="%.1f" y="%.1f"%s%s>%s</text>', x, y, class and ' class="' .. class .. '"' or "", anchor and ' text-anchor="' .. anchor .. '"' or "", safe(text))
  end

  local start, bend = Y(slope * 10 ^ x0), X(ridge)
  add('<div class="roof%s%s"><svg viewBox="0 0 600 352">', steps and " steps" or "", color and " color" or "")
  if color then
    add('<path class="mem" d="M%d %dV%.1fL%.1f %dV%dZ"/><path class="math" d="M%.1f %dV%dH%dV%dZ"/>', left, floor, start, bend, top, floor, bend, floor, top, right, floor)
  else
    add('<path class="under" d="M%d %dV%.1fL%.1f %dH%dV%dZ"/><path class="axis" d="M%d %dV%dH%d"/>', left, floor, start, bend, top, right, floor, left, top - 8, floor, right)
  end
  for e = x0, x1 do
    local x = X(10 ^ e)
    if color and e > x0 and e < x1 then add('<path class="line" d="M%.1f %dV%.1f"/>', x, floor, math.max(top, Y(slope * 10 ^ e))) end
    if e < x1 then words(x, floor + 18, ("%g"):format(10 ^ e), "soft", e > x0 and "middle" or nil) end
  end
  for e = y0 + 1, math.ceil(log(peak)) - 1 do
    local y = Y(10 ^ e)
    if color then add('<path class="line" d="M%.1f %.1fH%d"/>', math.max(left, X(10 ^ e / slope)), y, right) end
    words(left - 7, y + 5, ("%g"):format(10 ^ e), "soft", "end")
  end
  if not color then add('<path class="line" d="M%d %.1fL%.1f %dH%d"/>', left, start, bend, top, right) end
  words(0, 13, math_units.unit, "soft")
  words(right, 347, "math for every byte moved (flop/byte)", "soft", "end")
  words(right, top - 9, math_units.label, nil, "end")
  add('<text transform="translate(%.1f %.1f) rotate(%.1f)" y="-9" text-anchor="middle">%s</text>', left + 0.8 * (bend - left), start + 0.8 * (top - start),
    math.deg(math.atan(top - start, bend - left)), safe(memory.label))

  local notes, boxes = {}, {}
  if steps then
    local path = {}
    for _, k in ipairs(all) do path[#path + 1] = ("%.1f %.1f"):format(X(k.x), Y(k.y)) end
    add('<path class="trail" d="M%s"/>', table.concat(path, "L"))
    for i, k in ipairs(all) do
      add('<circle class="stop" cx="%.1f" cy="%.1f" r="4" data-pick="%d"/><circle class="hit" cx="%.1f" cy="%.1f" r="22" data-pick="%d"/>', X(k.x), Y(k.y), i - 1, X(k.x), Y(k.y), i - 1)
    end
    local rows, columns = #all[1].cells, #(all[1].cells[1] or "")
    local size = 72 / math.max(rows, columns, 1)
    for r = 1, rows do
      for c = 1, columns do
        local look = ""
        for _, k in ipairs(all) do look = look .. ((k.cells[r] or ""):sub(c, c) .. "."):sub(1, 1) end
        add('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" data-look="%s" data-now="%s"/>', bend - 105 + size * (c - 1), floor - 86 + size * (r - 1), size - 1, size - 1, look, look:sub(1, 1))
      end
    end
    add('<circle class="now" r="8" style="transform: translate(%.1fpx, %.1fpx)"/>', X(all[1].x), Y(all[1].y))
  end
  for i, k in ipairs(all) do
    local x, y, up, name = X(k.x), Y(k.y), Y(k.y) - Y(reach(k)), safe(k.name)
    local share = ("%.0f%%"):format(100 * k.y / reach(k))
    if steps then
      boxes[i] = ('<span data-pick="%d" tabindex="0"%s>%s</span>'):format(i - 1, i == 1 and ' class="on"' or "", name)
      notes[i] = ('<span data-kernel="%s"%s><b>%s:</b> %s%s</span>'):format(name, i == 1 and ' class="on"' or "", name,
        i > 1 and ("%.3g× as fast as the first. "):format(k.y / all[1].y) or "", safe(k.note))
    else
      add('<g class="dot" data-kernel="%s" data-x="%.1f" data-y="%.1f" tabindex="0"><path style="transform-origin: 0 %.1fpx" d="M%.1f %.1fV%.1f"/>', name, x, y, y, x, y, y - up)
      if up > 25 then words(x + 9, y - up / 2 + 4, ("%.2g× to go"):format(reach(k) / k.y), "gap") end
      add('<circle cx="%.1f" cy="%.1f" r="6.5"/>', x, y)
      -- a name with no room beside its dot goes under it
      local wide = x + 13 + 9.5 * #k.name > right
      words(wide and right or x + 13, y + (wide and 26 or 5), k.name, nil, wide and "end" or nil)
      add("</g>")
      boxes[i] = ('<span data-kernel="%s" tabindex="0" style="--part: %s">%s <i>%s</i></span>'):format(name, share, name, share)
      notes[i] = ('<span data-kernel="%s"><b>%s</b> %g %s, %s of what it could reach. %s</span>'):format(name, name, k.y, math_units.unit, share, safe(k.note))
    end
  end
  add("</svg>")
  if steps or bars then add('<div class="picks">%s</div>', table.concat(boxes)) end
  add('<p class="note">%s%s</p></div>', steps and "" or '<span class="hint">' .. (bars and "how much of the roof each one reaches. Point at the chart or a box"
    or "point anywhere in the chart, or tap it, to read the nearest kernel") .. "</span>", table.concat(notes))
  return pandoc.RawBlock("html", table.concat(out))
end

-- A ```results block becomes a table with its numbers drawn in the middle. The first line says what is
-- measured. "misses: plain, tiled" gives every row two numbers, drawn as a hollow dot and a blue one;
-- with only "misses" a row has one number and a bar, blue if its name is in **bold**. A line ending in a
-- colon starts a group. A unit goes right after its number: 4.3%
local function results(code)
  local safe = function(s) return (s:gsub("&", "&amp;"):gsub("<", "&lt;")) end
  local lines = pandoc.List()
  for line in (code .. "\n"):gmatch("%s*(.-)%s*\n") do if line ~= "" then lines:insert(line) end end
  local measured, before, after = (lines:remove(1) or ""):match("^([^:]+):?%s*([^,]*),?%s*(.*)$")
  if not measured or #lines == 0 then error("a results block needs a line saying what is measured, and then its rows") end
  local pair, rows, most, unit = after ~= "", pandoc.List(), 0, ""
  for _, line in ipairs(lines) do
    local group, name, a, u, b = line:match("^(.*):$"), nil, nil, nil, nil
    if group then
      rows:insert { group = group }
    else
      if pair then name, a, u, b = line:match("^(.-)%s+([%d.]+)(%S*)%s+([%d.]+)%S*$") else name, a, u = line:match("^(.-)%s+([%d.]+)(%S*)$") end
      if not name then error("results: cannot read `" .. line .. "`") end
      local bold = name:match("^%*%*(.*)%*%*$")
      rows:insert { name = bold or name, hot = bold ~= nil, a = a, b = b }
      most, unit = math.max(most, tonumber(a), tonumber(b) or 0), u
    end
  end
  if most == 0 then error("results: every number is 0") end
  local step = 10 ^ math.floor(math.log(most / 4.3, 10)) -- 1, 2 or 5 times a power of ten, with four or so to the axis
  for _, times in ipairs { 1, 2, 5, 10 } do if most / (step * times) <= 4.3 then step = step * times break end end
  local top = most * (pair and 1.12 or 1.33) -- a bar has its number after it
  local at = function(v) return ("%.2f%%"):format(100 * v / top) end

  local scale = ""
  for i = 0, math.floor(most / step) do scale = scale .. ('<span style="left: %s">%g%s</span>'):format(at(i * step), i * step, i > 0 and unit or "") end
  local out = { ('<table style="--tick: %s">\n<thead><tr><th>%s</th><th class="plot">%s</th>'):format(at(step), safe(measured), scale) }
  if pair then out[1] = out[1] .. ('<th class="n"><span class="was"></span>%s</th><th class="n hot"><span class="now"></span>%s</th>'):format(safe(before), safe(after)) end
  out[1] = out[1] .. "</tr></thead>\n<tbody>"
  for _, row in ipairs(rows) do
    if row.group then
      out[#out + 1] = ('<tr class="group"><td colspan="%d">%s</td></tr>'):format(pair and 4 or 2, safe(row.group))
    elseif pair then
      local a, b = tonumber(row.a), tonumber(row.b)
      out[#out + 1] = ('<tr><td>%s</td><td class="plot"><i class="gain" style="left: %s; width: %s"></i><span class="was" style="left: %s"></span><span class="now" style="left: %s"></span></td><td class="n">%s%s</td><td class="n hot">%s%s</td></tr>'):format(
        safe(row.name), at(math.min(a, b)), at(math.abs(a - b)), at(a), at(b), row.a, unit, row.b, unit)
    else
      local hot = row.hot and " hot" or ""
      out[#out + 1] = ('<tr><td>%s</td><td class="plot"><i class="bar%s" style="width: %s"></i><b class="value%s" style="left: %s">%s%s</b></td></tr>'):format(
        safe(row.name), hot, at(tonumber(row.a)), hot, at(tonumber(row.a)), row.a, unit)
    end
  end
  return pandoc.RawBlock("html", table.concat(out, "\n") .. "\n</tbody>\n</table>")
end

function Pandoc(doc)
  local number_sections = doc.meta["number-sections"] == true
  local screenshots = doc.meta.screenshots == true

  -- an opening graphic that is a video needs a different tag in the template
  local hero = doc.meta.hero and pandoc.utils.stringify(doc.meta.hero) or ""
  doc.meta["hero-video"] = hero:match("%.mp4$") ~= nil or hero:match("%.webm$") ~= nil
  if hero:match("%.html$") then                                            -- a small program goes in the page as it is
    local _, code = pandoc.mediabag.fetch(hero); doc.meta["hero-html"] = pandoc.RawInline("html", code)
  end

  local top = 6
  doc:walk { Header = function(h) top = math.min(top, h.level) end }

  local section, figures, tables, algorithms, equations = { 0, 0, 0, 0, 0 }, 0, 0, 0, 0

  -- a ```flame, ```roofline or ```results block, and the ": caption {#fig:x}" under it, is a figure like any other
  local flames, roofs = false, false
  local drawn = function(el) return el.t == "Figure" and el.classes:find_if(function(c) return c == "flame" or c == "roofline" or c == "results" end) end
  doc = doc:walk {
    Blocks = function(blocks)
      local out = pandoc.List()
      for _, el in ipairs(blocks) do
        local before = out[#out]
        local file = el.t == "Figure" and el.content[1].content and el.content[1].content[1]
        if el.t == "CodeBlock" and el.classes:includes("flame") then
          out:insert(pandoc.Figure({ flame(el.text) }, {}, pandoc.Attr("", { "flame" })))
          flames = true
        elseif el.t == "CodeBlock" and el.classes:includes("roofline") then
          out:insert(pandoc.Figure({ roofline(el.text, el.classes) }, {}, pandoc.Attr("", { "roofline" })))
          roofs = true
        elseif el.t == "CodeBlock" and el.classes:includes("results") then
          out:insert(pandoc.Figure({ results(el.text) }, {}, pandoc.Attr("", { "results" })))
        elseif file and file.t == "Image" and file.src:match("%.html$") then
          local _, code = pandoc.mediabag.fetch(file.src)
          out:insert(pandoc.Figure({ pandoc.RawBlock("html", code) }, el.caption, pandoc.Attr(el.identifier)))
        elseif file and file.t == "Image" and file.src:match("%.flame$") then
          local _, list = pandoc.mediabag.fetch(file.src)
          out:insert(pandoc.Figure({ flame(list) }, el.caption, pandoc.Attr(el.identifier, { "flame" })))
          flames = true
        elseif before and drawn(before) and #before.caption.long == 0
          and el.t == "Para" and el.content[1].t == "Str" and el.content[1].text == ":" then
          before.identifier = take_label(el.content) or ""
          el.content:remove(1)
          el.content:remove(1)
          before.caption = { long = { pandoc.Plain(el.content) } }
        else
          out:insert(el)
        end
      end
      return out
    end,
    -- `das`{.step} in the text is tied to the box of that name
    Code = function(code)
      if code.classes:includes("step") then code.attributes["data-step"] = code.text return code end
    end,
  }
  doc.meta.flame, doc.meta.roofline = flames, roofs -- the template then adds the script

  -- 1. number things
  doc = doc:walk {
    Header = function(h)
      h.level = math.min(h.level - top + 2, 6)
      local name = pandoc.utils.stringify(h.content) -- what @sec:id says when headings show no number
      if number_sections and not h.classes:includes("unnumbered") then
        local depth = h.level - 1
        section[depth] = section[depth] + 1
        for i = depth + 1, #section do section[i] = 0 end
        local number = table.concat(section, ".", 1, depth)
        name = "Section " .. number
        h.content:insert(1, pandoc.Space())
        h.content:insert(1, pandoc.Span(number, { class = "secnum" }))
      end
      labels["sec:" .. h.identifier] = { text = name, id = h.identifier }
      return h
    end,

    Image = function(img)
      img.attributes.loading = "lazy"
      return img
    end,

    -- pandoc only makes a figure of an image that has a caption
    Para = function(p)
      if screenshots and #p.content == 1 and p.content[1].t == "Image" then
        return pandoc.Figure({ pandoc.Plain(p.content) })
      end
    end,

    Figure = function(fig)
      if #fig.caption.long == 0 then return nil end
      figures = figures + 1
      return number_caption(fig, fig.identifier, "Figure " .. figures)
    end,

    Table = function(tbl)
      if #tbl.caption.long == 0 then return nil end
      -- ": caption {#tbl:x}" — older pandocs leave the label in the text
      local id = take_label(tbl.caption.long[1].content)
      if id then tbl.identifier = id end
      tables = tables + 1
      return number_caption(tbl, tbl.identifier, "Table " .. tables)
    end,

    -- a ```algorithm block, and the ": caption {#alg:x}" under it if there is one
    Blocks = function(blocks)
      local out, i = pandoc.List(), 1
      while i <= #blocks do
        local el, after = blocks[i], blocks[i + 1]
        if el.t == "CodeBlock" and el.classes:includes("algorithm") then
          local caption, id
          if after and after.t == "Para" and after.content[1].t == "Str" and after.content[1].text == ":" then
            caption = after.content
            id = take_label(caption)
            algorithms = algorithms + 1
            local name = "Algorithm " .. algorithms
            if id then labels[id] = { text = name, id = id } end
            caption[1] = pandoc.Str(name .. ":")
            i = i + 1
          end
          out:extend(algorithm(el.text, caption, id))
        else
          out:insert(el)
        end
        i = i + 1
      end
      return out
    end,

    -- "$$ ... $$ {#eq:x}" — a display equation followed by a label
    Inlines = function(inlines)
      local out, i = pandoc.List(), 1
      while i <= #inlines do
        local el, j = inlines[i], i + 1
        if inlines[j] and (inlines[j].t == "Space" or inlines[j].t == "SoftBreak") then j = j + 1 end
        local id = el.t == "Math" and el.mathtype == "DisplayMath"
          and inlines[j] and inlines[j].t == "Str" and inlines[j].text:match("^{#(eq:[%w_-]+)}$")
        if id then
          equations = equations + 1
          labels[id] = { text = "(" .. equations .. ")", id = id }
          el.text = el.text .. "\\tag{" .. equations .. "}"
          out:insert(pandoc.Span(el, { id = id }))
          i = j + 1
        else
          out:insert(el)
          i = i + 1
        end
      end
      return out
    end,
  }

  -- 2. resolve references. Anything that is not one of ours is a real
  --    citation and is left for citeproc.
  doc = doc:walk {
    Cite = function(cite)
      local out = pandoc.List()
      for i, c in ipairs(cite.citations) do
        local label = labels[c.id]
        if not label then
          if c.id:match("^%a+:") then
            io.stderr:write((PANDOC_STATE.input_files[1] or "") .. ": @" .. c.id .. " does not match any label\n")
          end
          return nil
        end
        if i > 1 then out:extend { pandoc.Str(","), pandoc.Space() } end
        out:insert(pandoc.Link(label.text, "#" .. label.id))
      end
      return out
    end,
  }

  --    In a post of screenshots, mark each figure for the stylesheet and
  --    let its image open full size when clicked.
  if screenshots then
    doc = doc:walk {
      Figure = function(fig)
        fig.classes:insert("shot")
        return fig:walk { Image = function(img) return pandoc.Link(img, img.src) end }
      end,
    }
  end

  -- 3. citations, when the post names a bibliography
  if doc.meta.bibliography or doc.meta.references then
    doc.meta["link-citations"] = true
    doc = pandoc.utils.citeproc(doc)
    for i, block in ipairs(doc.blocks) do
      if block.t == "Div" and block.identifier == "refs" and #block.content > 0 then
        doc.blocks:insert(i, pandoc.Header(2, "References", pandoc.Attr("references", { "unnumbered" })))
        break
      end
    end
  end

  -- 4. the contents list, from the headings as they now stand
  if doc.meta.toc ~= false then
    local list = pandoc.structure.table_of_contents(doc.blocks, pandoc.WriterOptions { toc_depth = 3 })
    if #list.content > 0 then doc.meta.contents = pandoc.MetaBlocks { list } end
  end

  -- 5. footnotes -> sidenotes. The checkbox is what lets a narrow screen
  --    open a note by tapping its number, with no javascript.
  --    A space typed before a [^x] is dropped, so the number sits against its word.
  doc = doc:walk {
    Inlines = function(inlines)
      for i = #inlines - 1, 1, -1 do
        if inlines[i + 1].t == "Note" and (inlines[i].t == "Space" or inlines[i].t == "SoftBreak") then inlines:remove(i) end
      end
      return inlines
    end,
  }
  local notes = 0
  doc = doc:walk {
    Note = function(note)
      notes = notes + 1
      local open = string.format(
        '<input type="checkbox" id="sn-%d" class="sn-toggle">' ..
        '<label for="sn-%d" class="sn-ref"><sup>%d</sup></label>' ..
        '<span class="sidenote"><sup>%d</sup> ', notes, notes, notes, notes)
      local out = pandoc.List { pandoc.RawInline("html", open) }
      out:extend(pandoc.utils.blocks_to_inlines(note.content, { pandoc.LineBreak(), pandoc.LineBreak() }))
      out:insert(pandoc.RawInline("html", "</span>"))
      return out
    end,
  }

  return doc
end
