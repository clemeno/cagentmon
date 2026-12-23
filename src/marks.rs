//! What a transcript's text holds to open or copy: its links, its passages between
//! backticks and its quotes, each followed by a copy button.

use std::ops::Range;
use std::sync::Arc;

use eframe::egui::epaint::text::LayoutSection;
use eframe::egui::text::{ByteIndex, CCursor, TextWrapping};
use eframe::egui::{
    Button, CursorIcon, Galley, Label, OpenUrl, Pos2, Rect, Response, RichText, TextStyle, Ui, UiBuilder, WidgetText,
    vec2,
};
use egui_commonmark::{CommonMarkCache, CommonMarkViewer};
use pulldown_cmark::{Event, Options, Parser, Tag, TagEnd, TextMergeWithOffset};

use crate::COPY;

/// The width of a copy button.
pub const BUTTON: f32 = 14.0;

/// A link, a passage between backticks or a quote.
#[derive(Debug, PartialEq)]
pub struct Mark {
    /// Its place in the text; empty for a quote: where its button goes.
    at: Range<usize>,
    /// What its button copies: a link's address, else the text.
    copy: String,
    b_link: bool,
    /// The text of a link in a quote, which `markdown` underlines: the viewer would show it as
    /// gray as the quote. Empty for any other mark.
    quoted: String,
}

/// The web addresses in `s`, each without the punctuation of the sentence around it; not
/// one cut by an ellipsis, which would open another page.
fn urls(s: &str) -> Vec<Range<usize>> {
    let mut found = Vec::new();
    let mut from = 0;
    while let Some(i) = ["https://", "http://"].iter().filter_map(|p| s[from..].find(p)).min() {
        let start = from + i;
        let b_out = |c: char| c.is_whitespace() || c.is_control() || "<>\"`|\\^…«»“”".contains(c);
        let end = s[start..].find(b_out).map_or(s.len(), |n| start + n);
        from = end;
        let mut url = &s[start..end];
        loop {
            let mut cut = url.trim_end_matches(['.', ',', ';', ':', '!', '?', '\'', '’', '*', '_', '~']);
            for (open, close) in [('(', ')'), ('[', ']')] {
                if cut.ends_with(close) && cut.matches(close).count() > cut.matches(open).count() {
                    cut = &cut[..cut.len() - 1];
                }
            }
            if cut == url {
                break;
            }
            url = cut;
        }
        let b_host = !url.ends_with("//");
        if b_host && !s[end..].starts_with('…') {
            found.push(start..start + url.len());
        }
    }
    found
}

/// The marks of a Markdown `text`, in order, and that text for `markdown`: its bare
/// addresses made links, and `$n$`, a formula to the viewer, where mark n's button goes.
pub fn scan(text: &str) -> (Vec<Mark>, String) {
    // the viewer's own, formulas aside
    let options = Options::ENABLE_TABLES
        | Options::ENABLE_TASKLISTS
        | Options::ENABLE_STRIKETHROUGH
        | Options::ENABLE_FOOTNOTES
        | Options::ENABLE_DEFINITION_LIST;
    let mut marks = Vec::new();
    // what goes where, in place of the text there
    let mut edits: Vec<(Range<usize>, String)> = Vec::new();
    let mut b_block = false;
    // the links and images around the event, and the address of the link
    let mut depth = 0;
    let mut dest = String::new();
    // the gray quotes around the event, and the text so far of the link in them
    let mut quotes = 0;
    let mut quoted: Option<String> = None;
    // where the last text that a button can follow ends
    let mut end = 0;
    for (event, at) in TextMergeWithOffset::new(Parser::new_ext(text, options).into_offset_iter()) {
        let n = marks.len();
        match event {
            Event::Start(Tag::CodeBlock(_)) => b_block = true,
            Event::End(TagEnd::CodeBlock) => b_block = false,
            Event::Start(Tag::Image { .. }) => depth += 1,
            // not an alert (`> [!NOTE]`), whose links the viewer colors
            Event::Start(Tag::BlockQuote(_)) => {
                let b_alert = text[at].trim_start_matches(['>', ' ']).starts_with("[!");
                quotes += usize::from(quotes > 0 || !b_alert);
            }
            Event::Start(Tag::Link { dest_url, .. }) => {
                quoted = (depth == 0 && quotes > 0).then(String::new);
                depth += 1;
                dest = dest_url.to_string();
            }
            Event::End(TagEnd::Image) => {
                depth -= 1;
                end = at.end;
            }
            Event::End(TagEnd::Link) => {
                depth -= 1;
                end = at.end;
                if depth == 0 {
                    let quoted = quoted.take().unwrap_or_default();
                    let from = if quoted.is_empty() { end } else { at.start };
                    edits.push((from..end, format!("${n}$")));
                    marks.push(Mark { at, copy: std::mem::take(&mut dest), b_link: true, quoted });
                }
            }
            Event::End(TagEnd::Emphasis | TagEnd::Strong | TagEnd::Strikethrough) | Event::InlineHtml(_) => {
                end = at.end;
            }
            // the text of a link in a quote: drawn from there, not from the viewer's
            Event::Text(t) | Event::Code(t) if let Some(q) = &mut quoted => q.push_str(&t),
            Event::SoftBreak | Event::HardBreak if let Some(q) = &mut quoted => q.push(' '),
            Event::Code(code) => {
                end = at.end;
                if depth == 0 {
                    let b_link = urls(&code).first() == Some(&(0..code.len()));
                    let quoted = if b_link && quotes > 0 { code.to_string() } else { String::new() };
                    if b_link && quoted.is_empty() {
                        edits.push((at.start..at.start, "[".into()));
                        edits.push((end..end, format!("](<{code}>)")));
                    }
                    let from = if quoted.is_empty() { end } else { at.start };
                    edits.push((from..end, format!("${n}$")));
                    marks.push(Mark { at, copy: code.to_string(), b_link, quoted });
                }
            }
            Event::Text(_) | Event::Html(_) => {
                // the viewer shows a code block or HTML as it is: nothing to insert there
                let b_inline = !b_block && matches!(event, Event::Text(_));
                let found = if depth == 0 { urls(&text[at.clone()]) } else { Vec::new() };
                if b_inline {
                    end = at.end;
                    // a $ of the text would open a formula
                    for (i, _) in text[at.clone()].match_indices('$') {
                        let i_text = at.start + i;
                        let escapes = text[..i_text].bytes().rev().take_while(|&b| b == b'\\').count();
                        if escapes % 2 == 0 && !found.iter().any(|u| u.contains(&i)) {
                            edits.push((i_text..i_text, "\\".into()));
                        }
                    }
                }
                for u in found {
                    let at = at.start + u.start..at.start + u.end;
                    let copy = text[at.clone()].to_string();
                    let quoted = if b_inline && quotes > 0 { copy.clone() } else { String::new() };
                    if !quoted.is_empty() {
                        edits.push((at.clone(), format!("${}$", marks.len())));
                    } else if b_inline {
                        edits.push((at.start..at.start, "<".into()));
                        edits.push((at.end..at.end, format!(">${}$", marks.len())));
                    }
                    marks.push(Mark { at, copy, b_link: true, quoted });
                }
            }
            // a quote of a code block alone has that block's button
            Event::End(TagEnd::BlockQuote(_)) => {
                quotes = quotes.saturating_sub(1);
                if end <= at.start {
                    continue;
                }
                let unquoted = |l: &str| match l.trim_start().strip_prefix('>') {
                    Some(l) => l.strip_prefix(' ').unwrap_or(l).to_string(),
                    None => l.to_string(),
                };
                let copy = text[at].lines().map(unquoted).collect::<Vec<_>>().join("\n").trim().to_string();
                // the space keeps it apart from the button of a link or a passage that ends the quote
                edits.push((end..end, format!(" ${n}$")));
                marks.push(Mark { at: end..end, copy, b_link: false, quoted: String::new() });
            }
            _ => {}
        }
    }
    // stable: what goes to the same place stays in order
    edits.sort_by_key(|e| e.0.start);
    let mut out = String::with_capacity(text.len() + 8 * edits.len());
    let mut from = 0;
    for (at, edit) in edits {
        out.push_str(&text[from..at.start]);
        // two formulas side by side would read as one, `$$`
        if out.ends_with('$') && edit.starts_with('$') {
            out.push(' ');
        }
        out.push_str(&edit);
        from = at.end;
    }
    out.push_str(&text[from..]);
    (marks, out)
}

/// The button that copies `text`: a ✔ once clicked, until the pointer leaves it.
fn copy_button(ui: &mut Ui, text: &str) {
    let id = ui.next_auto_id().with("copied");
    let b_copied = ui.data(|d| d.get_temp(id).unwrap_or(false));
    let button = Button::new(if b_copied { "✔" } else { COPY }).small().frame(false).min_size(vec2(BUTTON, 0.0));
    let button = ui.add(button).on_hover_text("Copy");
    if button.clicked() {
        ui.copy_text(text.to_string());
        ui.data_mut(|d| d.insert_temp(id, true));
    } else if b_copied && !button.hovered() {
        ui.data_mut(|d| d.remove::<bool>(id));
    }
}

/// `text` as formatted Markdown, with its copy buttons.
pub fn markdown(ui: &mut Ui, cache: &mut CommonMarkCache, text: &str) {
    let (marks, text) = scan(text);
    let button = move |ui: &mut Ui, n: &str, _: bool| match n.parse().ok().and_then(|n: usize| marks.get(n)) {
        Some(m) => {
            if !m.quoted.is_empty() {
                ui.hyperlink_to(RichText::new(&m.quoted).weak().underline(), &m.copy);
            }
            copy_button(ui, &m.copy);
        }
        // a formula of the text's own
        None => _ = ui.label(format!("${n}$")),
    };
    // a link's text may name another address than the one it opens
    ui.style_mut().url_in_tooltip = true;
    CommonMarkViewer::new().render_math_fn(Some(&button)).show(ui, cache, &text);
}

/// `text` as it is, its links colored, with room for a button after each of its `marks`.
pub fn layout(ui: &Ui, text: RichText, marks: &[Mark], wrap: TextWrapping) -> Arc<Galley> {
    let job = WidgetText::from(text).into_layout_job(ui.style(), TextStyle::Body.into(), ui.text_valign());
    let mut job = Arc::unwrap_or_clone(job);
    job.wrap = wrap;
    if !marks.is_empty()
        && let Some(whole) = job.sections.pop()
    {
        let (mut from, mut room) = (0, 0.0);
        let end = job.text.len();
        for (at, b_link) in marks.iter().map(|m| (m.at.clone(), m.b_link)).chain([(end..end, false)]) {
            for (range, b_link) in [(from..at.start, false), (at.clone(), b_link)] {
                if !range.is_empty() {
                    let mut format = whole.format.clone();
                    if b_link {
                        format.color = ui.visuals().hyperlink_color;
                    }
                    let byte_range = ByteIndex(range.start)..ByteIndex(range.end);
                    job.sections.push(LayoutSection { leading_space: std::mem::take(&mut room), byte_range, format });
                }
            }
            (from, room) = (at.end, room + BUTTON);
        }
    }
    ui.fonts_mut(|f| f.layout_job(job))
}

/// Draws a `galley` of `layout`, its links opening on a click, and the buttons of its `marks`.
pub fn show(ui: &mut Ui, galley: Arc<Galley>, marks: &[Mark]) -> Response {
    // no tooltip of a shrunk text, whole: its toggle shows it
    let label = ui.add(Label::new(galley.clone()).show_tooltip_when_elided(false));
    let chars = |bytes: usize| galley.text()[..bytes].chars().count();
    let link = |p: Pos2| {
        let i = galley.cursor_from_pos(p - label.rect.min).index.0;
        marks.iter().find(|m| m.b_link && (chars(m.at.start)..chars(m.at.end)).contains(&i))
    };
    if let Some(m) = label.hover_pos().and_then(link) {
        ui.set_cursor_icon(CursorIcon::PointingHand);
        if label.clicked() {
            ui.open_url(OpenUrl::new_tab(&m.copy));
        }
    }
    // the characters shown, without the … of a shrunk text nor the newline it replaces
    let b_newline = galley.elided && galley.rows.last().is_some_and(|r| r.ends_with_newline);
    let shown = galley.end().index.0 - usize::from(galley.elided) - usize::from(b_newline);
    let (mut last, mut room) = (0, 0.0);
    for m in marks {
        let (n, c) = (chars(m.at.end), galley.text()[..m.at.end].chars().next_back());
        let Some(c) = c.filter(|_| n <= shown) else {
            break;
        };
        // two buttons at one place: side by side
        room = if n == last { room + BUTTON } else { 0.0 };
        last = n;
        // from the character before it: the one after may be on the next row
        let before = galley.pos_from_cursor(CCursor::new(n - 1)).translate(label.rect.min.to_vec2());
        let font = galley.job.sections[0].format.font_id.clone();
        let width = |c: char| ui.fonts_mut(|f| f.glyph_width(&font, c));
        // past the … of a shrunk text, which takes the place right after its last character
        let dots = if galley.elided && n == shown { width('…') } else { 0.0 };
        let x = before.left() + width(c) + dots + room;
        let place = Rect::from_min_size(Pos2::new(x, before.top()), vec2(BUTTON, before.height()));
        copy_button(&mut ui.new_child(UiBuilder::new().max_rect(place)), &m.copy);
    }
    label
}

/// `text` as it is on a label, with the buttons of its links, and of its passages between
/// backticks and quotes too when `b_all`.
pub fn label(ui: &mut Ui, text: RichText, b_all: bool) {
    let mut marks = scan(text.text()).0;
    marks.retain(|m| b_all || m.b_link);
    if marks.is_empty() {
        ui.label(text);
        return;
    }
    let galley = layout(ui, text, &marks, TextWrapping::wrap_at_width(ui.available_width() - BUTTON));
    show(ui, galley, &marks);
}

#[cfg(test)]
mod tests {
    use super::*;

    /// What the buttons of `text` copy, and what the viewer gets.
    fn copies(text: &str) -> (Vec<String>, String) {
        let (marks, out) = scan(text);
        (marks.into_iter().map(|m| m.copy).collect(), out)
    }

    #[test]
    fn links_passages_and_quotes_get_their_button() {
        let (got, out) = copies("See [the doc](https://a.b/c), `cargo test` or https://d.e/f_g(h).");
        assert_eq!(got, ["https://a.b/c", "cargo test", "https://d.e/f_g(h)"]);
        assert_eq!(out, "See [the doc](https://a.b/c)$0$, `cargo test`$1$ or <https://d.e/f_g(h)>$2$.");
        // an address between backticks opens too; a passage in a link is the link's
        let (got, out) = copies("`http://localhost:3000` [`x`](src/x.rs)");
        assert_eq!(got, ["http://localhost:3000", "src/x.rs"]);
        assert_eq!(out, "[`http://localhost:3000`](<http://localhost:3000>)$0$ [`x`](src/x.rs)$1$");
        // a quote's text without its marks, its button after that of the passage ending it
        let (got, out) = copies("> one\n>\n> - two `x`\n\nafter");
        assert_eq!(got, ["x", "one\n\n- two `x`"]);
        assert_eq!(out, "> one\n>\n> - two `x`$0$ $1$\n\nafter");
        // a code block has the viewer's button, alone in a quote too
        assert_eq!(copies("> ```\n> a `b` $c\n> ```").1, "> ```\n> a `b` $c\n> ```");
    }

    #[test]
    fn a_link_in_a_quote_is_drawn_underlined() {
        let text = "> [the $x\n> `doc`](https://a.b)`y`https://c.d `http://e` $z\n\n[f](https://g)";
        let (marks, out) = scan(text);
        assert_eq!(out, "> $0$`y`$1$ $2$ $3$ \\$z $4$\n\n[f](https://g)$5$");
        let quoted: Vec<_> = marks.iter().map(|m| &*m.quoted).collect();
        assert_eq!(quoted, ["the $x doc", "", "https://c.d", "http://e", "", ""]);
        // the viewer colors an alert's
        assert_eq!(copies("> [!NOTE]\n> https://a.b").1, "> [!NOTE]\n> <https://a.b>$0$ $1$");
    }

    #[test]
    fn a_dollar_of_the_text_opens_no_formula() {
        assert_eq!(copies("$HOME is `$x`, \\$5 or \\\\$6").1, "\\$HOME is `$x`$0$, \\$5 or \\\\\\$6");
        let (_, out) = copies("a $b `c`$d **`e`** https://f.g/$h |$|");
        let events: Vec<_> = Parser::new_ext(&out, Options::ENABLE_MATH).collect();
        let formulas = events.iter().filter_map(|e| if let Event::InlineMath(n) = e { Some(&**n) } else { None });
        assert_eq!(formulas.collect::<Vec<_>>(), ["0", "1", "2"]);
        assert!(events.contains(&Event::End(TagEnd::Strong)));
    }

    #[test]
    fn an_address_ends_before_its_sentence_does() {
        let found = |s: &'static str| urls(s).into_iter().map(|r| &s[r]).collect::<Vec<_>>();
        assert_eq!(found("(voir https://a.b/c?d=e#f), «http://g.h» !"), ["https://a.b/c?d=e#f", "http://g.h"]);
        // cut at LINE_MAX, or no address at all
        assert_eq!(found("https://a.b/cut… http:// https://"), [""; 0]);
    }

    #[test]
    fn a_shrunk_text_keeps_the_buttons_it_shows_past_its_ellipsis() {
        let ctx = eframe::egui::Context::default();
        // its passage at the end of the last row shown, then inside that row, then hidden
        for (text, n) in [("a\n`b`\nc", 1), ("a\n`b` c\nd", 1), ("a\nb\n`c`", 0)] {
            let mut out = ctx.run_ui(Default::default(), |ui| {
                let marks = scan(text).0;
                let wrap = TextWrapping { max_rows: 2, ..TextWrapping::wrap_at_width(200.0) };
                let galley = layout(ui, RichText::new(text), &marks, wrap);
                assert!(galley.elided);
                let end = galley.rows[1].rect().right();
                let at = ui.cursor().left();
                show(ui, galley, &marks);
                let buttons = ui.ctx().viewport(|v| {
                    let all = v.this_pass.widgets.get_layer(ui.layer_id());
                    all.filter(|w| w.sense.senses_click() && !w.sense.senses_drag()).map(|w| w.rect).collect::<Vec<_>>()
                });
                assert_eq!(buttons.len(), n, "{text}");
                if text.ends_with("`\nc") {
                    assert!(buttons[0].left() >= at + end - 0.5, "{buttons:?} over the … ending at {end}");
                }
            });
            out.textures_delta.clear();
        }
    }

    #[test]
    fn a_click_opens_a_link_and_its_button_copies_it() {
        use eframe::egui::{Context, Event, Modifiers, OutputCommand, PointerButton, RawInput, pos2};
        let mut cache = CommonMarkCache::default();
        for (text, b_markdown) in [("https://a.b/c", false), ("https://a.b/c", true), ("> https://a.b/c", true)] {
            let ctx = Context::default();
            let mut frame = |events: Vec<Event>| {
                let mut out = ctx.run_ui(RawInput { events, ..Default::default() }, |ui| {
                    if b_markdown {
                        markdown(ui, &mut cache, text);
                    } else {
                        label(ui, RichText::new(text), true);
                    }
                });
                out.textures_delta.clear();
                out.platform_output.commands
            };
            frame(Vec::new());
            let (mut b_opened, mut b_copied) = (false, false);
            // a click every 4 points along the row, over the link then its button
            for x in (0..50).map(|n| 4.0 * n as f32) {
                let pos = pos2(x, 10.0);
                let click = |pressed| Event::PointerButton {
                    pos,
                    button: PointerButton::Primary,
                    pressed,
                    modifiers: Modifiers::NONE,
                };
                frame(vec![Event::PointerMoved(pos)]);
                frame(vec![click(true)]);
                for c in frame(vec![click(false)]) {
                    b_opened |= matches!(&c, OutputCommand::OpenUrl(u) if u.url == "https://a.b/c");
                    b_copied |= matches!(&c, OutputCommand::CopyText(t) if t == "https://a.b/c");
                }
            }
            assert_eq!((b_opened, b_copied), (true, true), "{text}, markdown: {b_markdown}");
        }
    }
}
