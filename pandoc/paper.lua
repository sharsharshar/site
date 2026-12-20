-- paper.lua — the pandoc filter every page goes through.
--
--   headings      shifted so the top level in the file is <h2>
--   contents      the list beside a post, with section numbers; the headings
--                 show those numbers only with `number-sections: true`
--   footnotes     become sidenotes
--   screenshots   only in a post with `screenshots: true`: every image alone
--                 in a paragraph is a figure, held to a modest height by the
--                 stylesheet, and links to itself so it opens full size
--   figures, tables and labelled $$ equations are numbered
--   @fig:x  @tbl:x  @eq:x  @sec:heading-id   become links to them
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

function Pandoc(doc)
  local paper = doc.meta.paper == true
  local number_sections = paper and doc.meta["number-sections"] == true
  local screenshots = doc.meta.screenshots == true

  -- an opening graphic that is a video needs a different tag in the template
  local hero = doc.meta.hero and pandoc.utils.stringify(doc.meta.hero) or ""
  doc.meta["hero-video"] = hero:match("%.mp4$") ~= nil or hero:match("%.webm$") ~= nil

  local top = 6
  doc:walk { Header = function(h) top = math.min(top, h.level) end }

  local section, figures, tables, equations = { 0, 0, 0, 0, 0 }, 0, 0, 0

  -- 1. number things
  doc = doc:walk {
    Header = function(h)
      h.level = math.min(h.level - top + 2, 6)
      local name = pandoc.utils.stringify(h.content) -- what @sec:id says when headings show no number
      if paper and not h.classes:includes("unnumbered") then
        local depth = h.level - 1
        section[depth] = section[depth] + 1
        for i = depth + 1, #section do section[i] = 0 end
        local number = table.concat(section, ".", 1, depth)
        if number_sections then name = "Section " .. number end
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
      if not paper or #fig.caption.long == 0 then return nil end
      figures = figures + 1
      return number_caption(fig, fig.identifier, "Figure " .. figures)
    end,

    Table = function(tbl)
      if not paper or #tbl.caption.long == 0 then return nil end
      -- ": caption {#tbl:x}" — older pandocs leave the label in the text
      local text = tbl.caption.long[1].content
      local last = text[#text]
      local id = last and last.t == "Str" and last.text:match("^{#([%w:_-]+)}$")
      if id then
        text:remove()
        if #text > 0 and text[#text].t == "Space" then text:remove() end
        tbl.identifier = id
      end
      tables = tables + 1
      return number_caption(tbl, tbl.identifier, "Table " .. tables)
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

  -- 4. the contents list. It is built while the headings still carry their
  --    numbers, which are then taken off again unless the post wants them.
  if paper and doc.meta.toc ~= false then
    local list = pandoc.structure.table_of_contents(doc.blocks, pandoc.WriterOptions { toc_depth = 3 })
    if #list.content > 0 then doc.meta.contents = pandoc.MetaBlocks { list } end
  end
  if not number_sections then
    doc = doc:walk {
      Header = function(h)
        local first = h.content[1]
        if first and first.t == "Span" and first.classes:includes("secnum") then
          h.content:remove(1) -- the number
          h.content:remove(1) -- and the space after it
          return h
        end
      end,
    }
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
