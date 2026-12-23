//! Whether cagentmon knows the question dialog of a Claude Code version: the
//! functions of its code that the keys of `ask::keys` go through, read from
//! its program and compared with those of a version the keys were mapped
//! from. A version whose functions read the same takes typed answers at once;
//! any other needs cagentmon's keys checked against it, and its functions
//! added to KNOWN.

use std::collections::BTreeMap;
use std::sync::Mutex;

use memchr::memmem;

/// Each function the keys go through, by a piece of its text, where `*` is a
/// minified name. Its last match lies in the bundle's source (earlier ones sit
/// in its bytecode's string tables). A piece that opens with `({` opens an
/// arrow function's destructured parameters; any other lies inside a
/// `function` or a `class`.
const PARTS: [(&str, &str); 7] = [
    // one question, its options, and what a digit or Enter does there
    ("question", "Tab/Arrow keys to navigate"),
    // the dialog, from one question to the next
    ("questions", "(Image attached)"),
    ("review", "Review your answers"),
    ("select input", "({isDisabled:*=!1,jumpsGoToNo:"),
    (
        "multi-select state",
        "{options:*,defaultValue:*,onChange:*,onSubmit:*,onFocus:*,onCancel:*,isDisabled:*,submitButtonText:",
    ),
    ("multi-select", "{isDisabled:*,refuseInput:*,visibleOptionCount:*,overflowHint:"),
    // what drops a key typed too soon into a dialog: the pace of `terminal::answer` lives by it
    ("key guard", "{wantsEveryKey;last={input:"),
];

/// The dialogs the keys follow, as `cagentmon --dialog <version>` prints
/// them, by version: a minor version of its own, or a part that reads as in
/// none of them, needs the keys checked against it.
const KNOWN: [(&str, &str); 2] = [
    ("2.1.332", include_str!("dialog/2.1.332.txt")),
    // tried live: cargo test live -- --ignored
    ("2.1.337", include_str!("dialog/2.1.337.txt")),
];

/// Props that change only how the dialog looks, left out of the comparison.
const LOOKS: [&[u8]; 8] =
    [b"color", b"backgroundColor", b"dimColor", b"bold", b"italic", b"underline", b"strikethrough", b"inverse"];

/// The short keywords, which stay as they are among the minified names.
const KEEP: [&[u8]; 9] = [b"if", b"do", b"in", b"of", b"for", b"let", b"new", b"try", b"var"];

/// How far around its anchor a function may reach.
const REACH: usize = 1 << 20;

/// Each version's answer, None while its program is being read.
static CHECKED: Mutex<BTreeMap<String, Option<Result<(), String>>>> = Mutex::new(BTreeMap::new());

/// Whether cagentmon knows the question dialog of Claude Code `version`, or
/// why not; None while its program is read, on a thread of its own, the
/// first time it is asked.
pub fn known(version: &str) -> Option<Result<(), String>> {
    let mut checked = CHECKED.lock().unwrap_or_else(|e| e.into_inner());
    if let Some(r) = checked.get(version) {
        return r.clone();
    }
    checked.insert(version.to_string(), None);
    let v = version.to_string();
    std::thread::spawn(move || {
        let r = std::panic::catch_unwind(|| check(&v))
            .unwrap_or_else(|_| Err(format!("reading Claude Code {v}'s question dialog failed")));
        CHECKED.lock().unwrap_or_else(|e| e.into_inner()).insert(v, Some(r));
    });
    None
}

/// Whether the question dialog of Claude Code `version` reads, part by part,
/// as one of KNOWN's, in the same minor version.
pub fn check(version: &str) -> Result<(), String> {
    let minor = |v: &str| v.rsplit_once('.').map(|(m, _)| m.to_string());
    if !KNOWN.iter().any(|(k, _)| minor(k) == minor(version)) {
        let known = KNOWN.map(|(k, _)| k).join(", ");
        return Err(format!(
            "Claude Code {version} is a new minor version, cagentmon knows {known}: \
             its keys must be checked against its question dialog first (README, A new Claude Code version)"
        ));
    }
    let text = read(version)?;
    let now = parts(&text);
    let changed: Vec<&str> = PARTS
        .iter()
        .map(|(name, _)| *name)
        .filter(|name| !KNOWN.iter().any(|(_, k)| parts(k).get(name) == now.get(name)))
        .collect();
    if changed.is_empty() {
        return Ok(());
    }
    Err(format!(
        "Claude Code {version} changed its question dialog ({}): cagentmon's keys must be checked \
         against it, and cagentmon updated, before it types answers there (README, A new Claude Code version)",
        changed.join(", ")
    ))
}

/// The functions of Claude Code `version`'s question dialog, from its
/// program: each one under its `===== name` line, one statement per line.
pub fn read(version: &str) -> Result<String, String> {
    // it names the file: no path in it
    if version.is_empty() || !version.chars().all(|c| c.is_ascii_digit() || c == '.') {
        return Err(format!("{version:?} is not a Claude Code version"));
    }
    let path = std::env::home_dir().ok_or("no home folder")?.join(".local/share/claude/versions").join(version);
    // shortcut: reads the whole program (about 400 MB) at once; read it in pieces if memory gets tight
    let data = std::fs::read(&path)
        .map_err(|e| format!("cannot read Claude Code {version}'s program, {}: {e}", path.display()))?;
    let mut out = String::new();
    for (name, anchor) in PARTS {
        let code = function(&data, anchor).ok_or_else(|| {
            format!("Claude Code {version}'s question dialog has no {name} where cagentmon looks for it")
        })?;
        out += &format!("===== {name}\n{}\n", normalize(code));
    }
    Ok(out)
}

/// Each part of a `read` text, by name.
fn parts(text: &str) -> BTreeMap<&str, &str> {
    text.split("===== ").filter_map(|p| p.split_once('\n')).collect()
}

/// A byte of a name.
fn ident(c: u8) -> bool {
    c.is_ascii_alphanumeric() || c == b'_' || c == b'$'
}

/// Where the last match of `anchor` starts in `data`.
fn last_match(data: &[u8], anchor: &str) -> Option<usize> {
    let mut pieces = anchor.split('*').map(str::as_bytes);
    let first = pieces.next()?;
    let rest: Vec<&[u8]> = pieces.collect();
    let mut end = data.len();
    'matches: while let Some(at) = memmem::rfind(&data[..end], first) {
        end = at + first.len() - 1;
        let mut i = at + first.len();
        for piece in &rest {
            let name = data[i..].iter().take_while(|&&c| ident(c)).count();
            i += name;
            if name == 0 || !data[i..].starts_with(piece) {
                continue 'matches;
            }
            i += piece.len();
        }
        return Some(at);
    }
    None
}

/// The function at `anchor`'s last match in `data`: an arrow function whose
/// parameters it opens, or else the innermost `function` or `class` around it.
fn function<'a>(data: &'a [u8], anchor: &str) -> Option<&'a [u8]> {
    let at = last_match(data, anchor)?;
    let from = at.saturating_sub(REACH);
    let near = &data[from..data.len().min(at + REACH)];
    let at = at - from;
    if anchor.starts_with("({") {
        return Some(&near[at..body_end(near, at)?]);
    }
    let mut before = at;
    // the functions it finds first may be nested ones that end before it
    for _ in 0..1000 {
        let class = memmem::rfind(&near[..before], b"class ");
        let start = memmem::rfind(&near[..before], b"function").max(class)?;
        before = start;
        if start > 0 && ident(near[start - 1]) {
            continue;
        }
        let end = if Some(start) == class {
            // `class Name{` or `class Name extends Base{`, not the word in a string
            let brace = start + memchr::memchr(b'{', &near[start..])?;
            let b_head = near[start + 6..brace].iter().all(|&c| ident(c) || c == b' ' || c == b'.');
            close(near, brace).filter(|_| b_head)
        } else if matches!(near.get(start + 8), Some(b' ' | b'(' | b'*')) {
            body_end(near, start + memchr::memchr(b'(', &near[start..])?)
        } else {
            None
        };
        if let Some(end) = end.filter(|&end| end > at) {
            return Some(&near[start..end]);
        }
    }
    None
}

/// The end of the body of the function whose parameters open at `params`,
/// past `=>` for an arrow function.
fn body_end(code: &[u8], params: usize) -> Option<usize> {
    let mut i = close(code, params)?;
    if code[i..].starts_with(b"=>") {
        i += 2;
    }
    (code.get(i) == Some(&b'{')).then_some(())?;
    close(code, i)
}

/// The index past the bracket that closes the one at `i`, past the strings
/// and templates on the way. Only its own kind of bracket counts, so that a
/// regex literal such as `/\(/` in a body does not throw it off.
/// shortcut: a regex literal with a quote or a lone bracket of that kind
/// still does, and that part then reads as changed; skip regex literals if
/// one ever does
fn close(code: &[u8], mut i: usize) -> Option<usize> {
    let (open, shut) = match code[i] {
        b'(' => (b'(', b')'),
        b'[' => (b'[', b']'),
        _ => (b'{', b'}'),
    };
    let mut depth = 0;
    while i < code.len() {
        match code[i] {
            c if c == open => depth += 1,
            c if c == shut => {
                depth -= 1;
                if depth == 0 {
                    return Some(i + 1);
                }
            }
            b'"' | b'\'' | b'`' => {
                i = string_end(code, i)?;
                continue;
            }
            _ => {}
        }
        i += 1;
    }
    None
}

/// The index past the string or template that opens at `i`.
fn string_end(code: &[u8], mut i: usize) -> Option<usize> {
    let quote = code[i];
    i += 1;
    while i < code.len() {
        match code[i] {
            b'\\' => i += 2,
            c if c == quote => return Some(i + 1),
            b'$' if quote == b'`' && code.get(i + 1) == Some(&b'{') => i = close(code, i + 1)?,
            _ => i += 1,
        }
    }
    None
}

/// `code` as it stays from one build to the next: one statement per line,
/// short names as `_` (not a property after a single dot), memo slots as
/// `_[#]`, without the props of LOOKS.
fn normalize(code: &[u8]) -> String {
    let mut out = Vec::new();
    let mut i = 0;
    while i < code.len() {
        let c = code[i];
        if c == b'`' {
            // a template's text stays, its expressions are code
            let end = string_end(code, i).unwrap_or(code.len());
            while i < end {
                if code[i..end].starts_with(b"${") {
                    let k = close(code, i + 1).unwrap_or(end);
                    out.extend_from_slice(b"${");
                    out.extend_from_slice(normalize(&code[i + 2..k - 1]).as_bytes());
                    out.push(b'}');
                    i = k;
                } else {
                    let n = if code[i] == b'\\' { 2 } else { 1 };
                    out.extend_from_slice(&code[i..end.min(i + n)]);
                    i += n;
                }
            }
            i = end;
            continue;
        }
        if matches!(c, b'"' | b'\'') {
            let end = string_end(code, i).unwrap_or(code.len());
            out.extend_from_slice(&code[i..end]);
            i = end;
            continue;
        }
        if !ident(c) {
            out.push(c);
            if matches!(c, b';' | b'{' | b'}') {
                out.push(b'\n');
            }
            i += 1;
            continue;
        }
        let end = i + code[i..].iter().take_while(|&&c| ident(c)).count();
        let word = &code[i..end];
        let b_key = i > 0 && matches!(code[i - 1], b'{' | b',') && code.get(end) == Some(&b':');
        if b_key && LOOKS.contains(&word) {
            // its value runs to the next `,` or `}` of the same object
            let mut j = end + 1;
            while j < code.len() && !matches!(code[j], b',' | b'}') {
                j = match code[j] {
                    b'(' | b'[' | b'{' => close(code, j).unwrap_or(code.len()),
                    b'"' | b'\'' | b'`' => string_end(code, j).unwrap_or(code.len()),
                    _ => j + 1,
                };
            }
            if code.get(j) == Some(&b',') {
                j += 1;
            } else if out.last() == Some(&b',') {
                out.pop();
            }
            i = j;
            continue;
        }
        let b_property = i > 0 && code[i - 1] == b'.' && !code[..i].ends_with(b"...");
        if word.len() > 3 || c.is_ascii_digit() || b_property || KEEP.contains(&word) {
            out.extend_from_slice(word);
            i = end;
            continue;
        }
        out.push(b'_');
        i = end;
        // shortcut: any index of a short name reads as a memo slot (m[0] too)
        let digits = code[i..].iter().skip(1).take_while(|c| c.is_ascii_digit()).count();
        if code.get(i) == Some(&b'[') && digits > 0 && code.get(i + 1 + digits) == Some(&b']') {
            out.extend_from_slice(b"[#]");
            i += digits + 2;
        }
    }
    String::from_utf8_lossy(&out).into_owned()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn names_memo_slots_and_looks_leave_the_code() {
        let code = br#"let a=b.c(1),zz=[...zn];q[12]=O.key==="n";e(o,{color:x?"a":"b",children:y,bold:!0})"#;
        assert_eq!(normalize(code), "let _=_.c(1),_=[..._];\n_[#]=_.key===\"n\";\n_(_,{\nchildren:_}\n)");
        // strings stay whole, short words in them too; a template's expressions are code
        assert_eq!(normalize(br#"f("a b",`x ${y} \` z`)"#), r#"_("a b",`x ${_} \` z`)"#);
    }

    #[test]
    fn a_function_is_found_around_its_anchor() {
        let code = br#"var x=1;function A(h){let s="}";return h}function B(h){let t=`${h}}`;function C(){}if(h){return "Tab"}}var z;"#;
        assert_eq!(
            function(code, "Tab"),
            Some(&br#"function B(h){let t=`${h}}`;function C(){}if(h){return "Tab"}}"#[..])
        );
        let arrow = br#"g({isDisabled:a});var ii=({isDisabled:t=!1,jumpsGoToNo:i=(1)})=>{if(t){return i}};"#;
        let expected = &br#"({isDisabled:t=!1,jumpsGoToNo:i=(1)})=>{if(t){return i}}"#[..];
        assert_eq!(function(arrow, "({isDisabled:*=!1,jumpsGoToNo:"), Some(expected));
        // a class, its methods' braces counted; not the word in a string
        let class = br#"class Qh extends gv.t{last={input:""};drops(h){let s="a class {";if(h){return 700}}}"#;
        assert_eq!(function(class, "700"), Some(&class[..]));
        // `*` is a name, not any text
        assert_eq!(last_match(b"{a:b c,d:}", "{a:*,d:"), None);
        assert_eq!(last_match(b"{a:bc,d:} {a:,d:}", "{a:*,d:"), Some(0));
    }

    #[test]
    fn a_version_needs_a_known_minor_and_no_path() {
        assert!(check("2.2.0").unwrap_err().contains("new minor version"));
        assert!(read("2.1.0/../x").is_err());
    }

    /// Each known dialog as its program reads now, where it is still installed:
    /// a change to how the parts are found or normalized must update KNOWN.
    #[test]
    fn the_known_dialogs_read_as_their_programs() {
        for (version, text) in KNOWN {
            match read(version) {
                Ok(now) => {
                    assert!(now == text, "Claude Code {version}'s dialog no longer reads as src/dialog/{version}.txt")
                }
                Err(e) => eprintln!("skipped: {e}"),
            }
        }
    }
}
