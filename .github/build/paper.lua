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
  local text = pandoc.read("x " .. line .. notes, "markdown").blocks[1].content
  text:remove(1)
  text:remove(1)

  local out, comment, control = pandoc.List(), nil, false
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
      or i == 3 and word == "if" and text[1].text == "else" then
      out:insert(pandoc.Strong(el))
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

function Pandoc(doc)
  local number_sections = doc.meta["number-sections"] == true
  local screenshots = doc.meta.screenshots == true

  -- an opening graphic that is a video needs a different tag in the template
  local hero = doc.meta.hero and pandoc.utils.stringify(doc.meta.hero) or ""
  doc.meta["hero-video"] = hero:match("%.mp4$") ~= nil or hero:match("%.webm$") ~= nil

  local top = 6
  doc:walk { Header = function(h) top = math.min(top, h.level) end }

  local section, figures, tables, algorithms, equations = { 0, 0, 0, 0, 0 }, 0, 0, 0, 0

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
