--[[
  Obsidian callouts -> portable, package-free output.

  Obsidian writes callouts as a blockquote whose first line is a type marker:

      > [!NOTE]
      > Body text

      > [!WARNING] Custom Title
      > Body text

      >[!tip]- Folded, no space after the angle bracket

  Pandoc has no notion of this, so it renders the marker as literal text
  ("[!NOTE] Body text" inside a quote). This filter turns the marker into a
  bold title paragraph followed by the body, wrapped in a Div.

  Deliberately emits only Div/Para/Strong -- constructs every writer already
  understands. No tcolorbox, mdframed or framed, so it works on a minimal TeX
  install and in DOCX alike. DOCX styling hangs off the custom-style
  attributes, which a reference.docx can colour later without touching this
  file.
]]

-- Marker is a single Str inline: "[!NOTE]", "[!tip]-", "[!warning]+"
local MARKER = "^%[!([%a%-_]+)%]([%-%+]?)$"

--- Split a title line from the body at the first line break.
-- Returns (title_inlines, remaining_inlines).
local function split_at_break(inlines, start)
  local title, rest = {}, {}
  local seen_break = false
  for i = start, #inlines do
    local el = inlines[i]
    if not seen_break and (el.t == "SoftBreak" or el.t == "LineBreak") then
      seen_break = true
    elseif seen_break then
      rest[#rest + 1] = el
    else
      title[#title + 1] = el
    end
  end
  return title, rest
end

--- Trim leading/trailing Space inlines.
local function trim(inlines)
  local first, last = 1, #inlines
  while first <= last and inlines[first].t == "Space" do first = first + 1 end
  while last >= first and inlines[last].t == "Space" do last = last - 1 end
  local out = {}
  for i = first, last do out[#out + 1] = inlines[i] end
  return out
end

function BlockQuote(bq)
  local blocks = bq.content
  if #blocks == 0 then return nil end

  local head = blocks[1]
  if head.t ~= "Para" and head.t ~= "Plain" then return nil end

  local inlines = head.content
  if #inlines == 0 or inlines[1].t ~= "Str" then return nil end

  local kind = inlines[1].text:match(MARKER)
  if not kind then return nil end

  -- Anything after the marker on the same line is a custom title.
  local title_inlines, rest_inlines = split_at_break(inlines, 2)
  title_inlines = trim(title_inlines)

  if #title_inlines == 0 then
    title_inlines = { pandoc.Str(kind:upper()) }
  end

  local body = {}
  if #rest_inlines > 0 then
    body[#body + 1] = pandoc.Para(rest_inlines)
  end
  for i = 2, #blocks do
    body[#body + 1] = blocks[i]
  end

  -- Title first, body after, all kept inside a quote so the callout still
  -- reads as one set-off block the way Obsidian renders it.
  local content = { pandoc.Para({ pandoc.Strong(title_inlines) }) }
  for i = 1, #body do
    content[#content + 1] = body[i]
  end

  local classes = { "callout", "callout-" .. kind:lower() }
  return pandoc.Div({ pandoc.BlockQuote(content) },
                    pandoc.Attr("", classes, { ["custom-style"] = "Callout" }))
end
