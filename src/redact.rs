//! What looks like a secret in the lines of a file, hidden before they are
//! shown: the diffs of the edits a followed transcript shows.

/// What a hidden secret reads as.
pub const REDACTED: &str = "[REDACTED]";

/// Lowercase words that make a name a secret's, anywhere in it once its `_`,
/// `-` and `.` are dropped (`DB_PASSWORD`, `apiKey`, `api-key`, `csrf_token`,
/// `signing-key`; not `primary_key`).
const NAMES: [&str; 15] = [
    "password",
    "passwd",
    "passphrase",
    "secret",
    "token",
    "apikey",
    "accesskey",
    "privatekey",
    "encryptionkey",
    "signingkey",
    "masterkey",
    "hmackey",
    "jwtkey",
    "credential",
    "authorization",
];
/// The last part of a name (after `_`, `.` or `-`) that makes it a password's:
/// `DB_PASS`, `MYSQL_PWD`, `$dbpass`, not `bypass`.
const PARTS: [&str; 3] = ["pass", "pwd", "dbpass"];
/// What gives a password as the string literals after it: MySQL's `IDENTIFIED
/// BY '…'`, PHP's connections (`mysqli_connect(`, `new mysqli(`, `new \PDO(`),
/// JDBC's `DriverManager.getConnection(`.
const PHRASES: [&str; 5] = ["identified by", "mysqli_connect(", "mysqli(", "pdo(", "getconnection("];
/// How the keys of GitHub, GitLab, Slack, AWS, Google, npm, PyPI, OpenAI and
/// Anthropic start; 16 more characters at least make one.
const PREFIXES: [&str; 18] = [
    "ghp_",
    "gho_",
    "ghu_",
    "ghs_",
    "ghr_",
    "github_pat_",
    "glpat-",
    "xoxb-",
    "xoxp-",
    "xoxa-",
    "xoxr-",
    "xoxs-",
    "AKIA",
    "ASIA",
    "AIza",
    "npm_",
    "pypi-",
    "sk-",
];
/// The shortest run of letters and digits taken for a random key, when it mixes
/// upper and lower case and digits: a hex hash (a commit's) is not one.
const RANDOM_MIN: usize = 32;

/// The lines of a diff, each after its mark (` `, `-` or `+`), with what looks
/// like a secret hidden (see [`line`]), and the lines between a private key's
/// BEGIN and END lines too.
pub fn diff<'a>(lines: impl IntoIterator<Item = &'a str>) -> Vec<String> {
    let (mut b_key, mut b_named) = (false, false);
    lines
        .into_iter()
        .map(|l| {
            let (mark, text) = l.split_at(l.chars().next().map_or(0, char::len_utf8));
            // a marker line of its own: a key on one line (a JSON string) goes through `line`
            let b_begin =
                text.contains("-----BEGIN") && text.contains("PRIVATE KEY") && text.trim_end().ends_with("-----");
            let b_end = text.contains("-----END");
            let shown = match value_at(text).filter(|_| b_named) {
                _ if b_key && !b_begin && !b_end => REDACTED.to_string(),
                Some(at) => format!("{}{REDACTED}", &text[..at]),
                None => line(text),
            };
            b_key = (b_key || b_begin) && !b_end;
            b_named = names_next(text);
            format!("{mark}{shown}")
        })
        .collect()
}

/// Whether `text` names a secret whose value comes on the next line: a
/// Kubernetes `- name: DB_PASSWORD`, a JSON `"name": "DB_PASSWORD",`.
fn names_next(text: &str) -> bool {
    let t = text.trim().trim_start_matches(['-', ' ']).trim_end_matches(',');
    t.split_once(':')
        .is_some_and(|(k, v)| k.trim().trim_matches('"') == "name" && is_name(v.trim().trim_matches(['"', '\''])))
}

/// Where the value of a `value:` line starts (`value: x`, `"value": "x"`).
fn value_at(text: &str) -> Option<usize> {
    let t = text.trim_start().trim_start_matches('"');
    let rest = t.strip_prefix("value")?.trim_start_matches('"').trim_start();
    rest.strip_prefix(':').map(|v| text.len() - v.trim_start().len())
}

/// `s` with what looks like a secret replaced by [`REDACTED`]: a URL's
/// password, a key of a known shape or a random one, a password on a command
/// line, and the value given to a secret's name.
pub fn line(s: &str) -> String {
    named(&cli(&runs(&url_password(s))))
}

/// Whether `c` belongs to a name: `DB_PASSWORD`, `--password`, `db.password`.
fn in_name(c: char) -> bool {
    c.is_ascii_alphanumeric() || "_.-".contains(c)
}

/// Whether `name` is a secret's: a word of `NAMES` in it, a last part of
/// `PARTS`, an environment variable's key (`ENCRYPTION_KEY`, upper case, so
/// not `primary_key`), or an option ending in `pass` (`--requirepass`,
/// `-deststorepass`).
fn is_name(name: &str) -> bool {
    let lower = name.to_ascii_lowercase();
    let flat = lower.replace(['_', '-', '.'], "");
    NAMES.iter().any(|n| flat.contains(n))
        || lower.rsplit(['_', '.', '-']).next().is_some_and(|last| PARTS.contains(&last))
        || (name.ends_with("_KEY") && !name.contains(|c: char| c.is_ascii_lowercase()))
        || (name.starts_with('-') && lower.ends_with("pass"))
}

/// `s` with the password of each `scheme://user:password@host` hidden.
fn url_password(s: &str) -> String {
    let mut out = String::with_capacity(s.len());
    let mut rest = s;
    while let Some(i) = rest.find("://") {
        let (head, tail) = rest.split_at(i + 3);
        out.push_str(head);
        let end = tail.find(|c: char| c == '/' || c.is_whitespace() || c == '"' || c == '\'').unwrap_or(tail.len());
        let host = &tail[..end];
        match host.rfind('@').and_then(|at| host[..at].find(':').map(|colon| (colon, at))) {
            Some((colon, at)) => {
                out.push_str(&host[..=colon]);
                out.push_str(REDACTED);
                out.push_str(&host[at..]);
            }
            None => out.push_str(host),
        }
        rest = &tail[end..];
    }
    out.push_str(rest);
    out
}

/// `s` with each run of key characters (letters, digits, `_-+./`) that looks
/// like a key hidden: one of `PREFIXES` and 16 more, a JWT, or a random one.
fn runs(s: &str) -> String {
    let in_run = |c: char| c.is_ascii_alphanumeric() || "_-+./".contains(c);
    let random = |w: &str| {
        w.len() >= RANDOM_MIN
            && w.contains(|c: char| c.is_ascii_uppercase())
            && w.contains(|c: char| c.is_ascii_lowercase())
            && w.contains(|c: char| c.is_ascii_digit())
    };
    let mut out = String::with_capacity(s.len());
    let mut rest = s;
    while !rest.is_empty() {
        let (run, tail) = rest.split_at(rest.find(|c| !in_run(c)).unwrap_or(rest.len()));
        let b_issued = PREFIXES.iter().any(|p| run.len() >= p.len() + 16 && run.starts_with(p));
        let b_jwt = run.starts_with("eyJ") && run.matches('.').count() == 2 && run.len() >= 30;
        // split at dots, so a file's path or a module's is not one long run
        out.push_str(if b_issued || b_jwt || run.split('.').any(random) { REDACTED } else { run });
        let (other, next) = tail.split_at(tail.find(in_run).unwrap_or(tail.len()));
        out.push_str(other);
        rest = next;
    }
    out
}

/// `s` with a password given on a command line hidden: MySQL's or MariaDB's
/// `-pSECRET` (in a compose file's `["…", "-pSECRET"]` too), curl's
/// `-u user:SECRET`.
fn cli(s: &str) -> String {
    let lower = s.to_ascii_lowercase();
    let (b_mysql, b_curl) = (lower.contains("mysql") || lower.contains("mariadb"), lower.contains("curl"));
    if !b_mysql && !b_curl {
        return s.to_string();
    }
    let mut prev = "";
    let words: Vec<String> = s
        .split(' ')
        .map(|word| {
            let w = word.trim_start_matches(['"', '\'', '[']);
            let shown = if b_mysql && w.len() > 2 && w.starts_with("-p") {
                let lead = &word[..word.len() - w.len()];
                let tail = &w[w.trim_end_matches(['"', '\'', ']', ',', ')']).len()..];
                format!("{lead}-p{REDACTED}{tail}")
            } else if b_curl
                && matches!(prev, "-u" | "--user")
                && let Some((user, _)) = word.split_once(':')
            {
                format!("{user}:{REDACTED}")
            } else {
                word.to_string()
            };
            prev = word;
            shown
        })
        .collect();
    words.join(" ")
}

/// `s` with the value given to a secret's name hidden: the rest of a line that
/// sets one unquoted (`API_KEY=abc`, `password: two words`); a value glued to
/// one by `=` or `>` (`--password=x`, `Password=x;`, `<password>x</password>`);
/// an authorization's credentials; then each string literal after the first
/// name or phrase of `PHRASES`.
fn named(s: &str) -> String {
    let t = s.trim_start_matches(|c: char| c.is_whitespace() || "-\"'".contains(c));
    let t = t.strip_prefix("export ").unwrap_or(t);
    // not a comparison (`==`) or a path (`::`); PHP's `=>` sets
    if let Some(sep) = t.find(['=', ':']).filter(|&k| !t[k..].starts_with("==") && !t[k..].starts_with("::")) {
        let name = t[..sep].trim().trim_matches(['"', '\'']);
        let rest = &t[sep + if t[sep..].starts_with("=>") { 2 } else { 1 }..];
        let value = rest.trim();
        if !name.contains(char::is_whitespace) && is_name(name) && !value.is_empty() && !value.starts_with(['"', '\''])
        {
            return format!("{}{REDACTED}", &s[..s.len() - rest.trim_start().len()]);
        }
    }
    let s = glued(s);
    match after_name(&s) {
        Some(from) => literals(&s, from),
        None => s,
    }
}

/// `s` with each value glued to a secret's name by `=` or `>`, or after an
/// option's name and a space (`--password x`), hidden up to a `;`, `&`, `<`,
/// `,`, quote or space; and an authorization's credentials, or a header's in a
/// string (`'X-Api-Key: x'`), after its `:` or `=`, up to the end of their
/// string or line. Not a value after ` = `: code that names a secret without
/// giving it.
fn glued(s: &str) -> String {
    let mut out = String::with_capacity(s.len());
    let mut rest = s;
    while let Some(i) = rest.find(in_name) {
        let end = rest[i..].find(|c: char| !in_name(c)).map_or(rest.len(), |n| i + n);
        let name = &rest[i..end];
        out.push_str(&rest[..end]);
        rest = &rest[end..];
        if !is_name(name) {
            continue;
        }
        // past the closing quote of a quoted name: `name="connection.password">x`
        let quote = rest.len() - rest.trim_start_matches(['"', '\'']).len();
        let after = &rest[quote..];
        // a header in a string (`'X-Api-Key: x'`) reads to the string's end, as an authorization
        let b_quoted = out[..out.len() - name.len()].ends_with(['"', '\'']);
        let b_auth = name.to_ascii_lowercase().contains("authorization") || (b_quoted && after.starts_with(':'));
        // an option and its value: `--password x`, `--requirepass x`
        let b_option = name.starts_with('-') && after.starts_with(' ') && !after[1..].starts_with([' ', '-']);
        let start = if b_auth {
            after.find([':', '=']).filter(|&k| after[..k].trim().is_empty()).map(|k| quote + k + 1)
        } else if (after.starts_with(['=', '>']) && !after.starts_with("=>") && !after.starts_with("==")) || b_option {
            Some(quote + 1)
        } else {
            None
        };
        let Some(start) = start else { continue };
        let value = &rest[start..];
        let lead = value.len() - value.trim_start().len();
        let len = if b_auth {
            value.find(['"', '\'']).unwrap_or(value.len())
        } else {
            value.find(|c: char| c.is_whitespace() || ";&<,\"'".contains(c)).unwrap_or(value.len())
        };
        if value[..len].trim().is_empty() {
            continue;
        }
        out.push_str(&rest[..start + lead]);
        out.push_str(REDACTED);
        rest = &value[len..];
    }
    out.push_str(rest);
    out
}

/// The byte after the first secret's name in `s`, or after a phrase of `PHRASES`.
fn after_name(s: &str) -> Option<usize> {
    let lower = s.to_ascii_lowercase();
    let phrase = PHRASES.iter().filter_map(|p| lower.find(p).map(|i| i + p.len())).min();
    let mut i = 0;
    let name = loop {
        let Some(start) = s[i..].find(in_name).map(|k| i + k) else { break None };
        let end = s[start..].find(|c: char| !in_name(c)).map_or(s.len(), |k| start + k);
        if is_name(&s[start..end]) {
            break Some(end);
        }
        i = end;
    };
    phrase.into_iter().chain(name).min()
}

/// `s` with the text of each string literal that opens at or after byte
/// `from` hidden, and of each one inside a literal that holds `from`: between
/// two `"`, or two `'` the first of which follows no letter or digit, as an
/// apostrophe does.
fn literals(s: &str, from: usize) -> String {
    let b = s.as_bytes();
    let mut out = String::with_capacity(s.len());
    let (mut i, mut kept) = (0, 0);
    while i < b.len() {
        let q = b[i];
        let b_opens = q == b'"' || (q == b'\'' && (i == 0 || !b[i - 1].is_ascii_alphanumeric()));
        // only after a quote: a byte inside a multibyte character is no boundary
        let close = if b_opens { s[i + 1..].find(q as char) } else { None };
        match close {
            Some(len) => {
                if i >= from && len > 0 {
                    out.push_str(&s[kept..=i]);
                    out.push_str(REDACTED);
                    kept = i + 1 + len;
                } else if i < from && i + 1 + len > from {
                    // the name is inside this literal: `'{"password":"x"}'`, `"… IDENTIFIED BY 'x'"`
                    out.push_str(&s[kept..=i]);
                    out.push_str(&literals(&s[i + 1..i + 1 + len], from - i - 1));
                    kept = i + 1 + len;
                }
                i += len + 2;
            }
            None => i += 1,
        }
    }
    out.push_str(&s[kept..]);
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn secrets_are_hidden_and_code_stays() {
        let cases = [
            ("API_KEY=abcd1234efgh5678", "API_KEY=[REDACTED]"),
            ("export GITHUB_TOKEN=x1", "export GITHUB_TOKEN=[REDACTED]"),
            ("  - secret: hunter2", "  - secret: [REDACTED]"),
            ("db.password=hunter2", "db.password=[REDACTED]"),
            ("DB_PASS=hunter2", "DB_PASS=[REDACTED]"),
            ("MYSQL_PWD=hunter2", "MYSQL_PWD=[REDACTED]"),
            ("ENCRYPTION_KEY=9fceb02d0ae598e95dc970b74767f19372d61af8", "ENCRYPTION_KEY=[REDACTED]"),
            (r#"    "apiKey": "abc","#, r#"    "apiKey": "[REDACTED]","#),
            (r#"const PASSWORD: &str = "hunter2";"#, r#"const PASSWORD: &str = "[REDACTED]";"#),
            ("password = 'p4ss'", "password = '[REDACTED]'"),
            ("$dbpass = 'hunter2';", "$dbpass = '[REDACTED]';"),
            ("    'pass' => 'hunter2',", "    'pass' => '[REDACTED]',"),
            ("Authorization: Bearer abc.def", "Authorization: [REDACTED]"),
            (
                r#"curl -H "Authorization: Basic YWRtaW46aHVudGVyMg==" https://api.example.com"#,
                r#"curl -H "Authorization: [REDACTED]" https://api.example.com"#,
            ),
            (
                "docker run -e MYSQL_ROOT_PASSWORD=hunter2 mysql:8",
                "docker run -e MYSQL_ROOT_PASSWORD=[REDACTED] mysql:8",
            ),
            ("mysqldump -u root --password=hunter2 app", "mysqldump -u root --password=[REDACTED] app"),
            ("mysql -uroot -phunter2 app", "mysql -uroot -p[REDACTED] app"),
            ("curl -u admin:hunter2 https://x.test", "curl -u admin:[REDACTED] https://x.test"),
            (
                r#"  "Default": "Server=db;User Id=sa;Password=hunter2;""#,
                r#"  "Default": "Server=db;User Id=sa;Password=[REDACTED];""#,
            ),
            (
                "url=jdbc:mysql://db:3306/app?user=root&password=hunter2",
                "url=jdbc:mysql://db:3306/app?user=root&password=[REDACTED]",
            ),
            ("<password>hunter2</password>", "<password>[REDACTED]</password>"),
            (
                r#"<property name="connection.password">hunter2</property>"#,
                r#"<property name="connection.password">[REDACTED]</property>"#,
            ),
            ("CREATE USER 'app'@'%' IDENTIFIED BY 'hunter2';", "CREATE USER 'app'@'%' IDENTIFIED BY '[REDACTED]';"),
            (
                "$db = mysqli_connect('db', 'root', 'hunter2');",
                "$db = mysqli_connect('[REDACTED]', '[REDACTED]', '[REDACTED]');",
            ),
            // the name inside a string: SQL in a call, JSON in a shell argument
            (
                r#"mysql -e "CREATE USER 'app'@'%' IDENTIFIED BY 'hunter2'""#,
                r#"mysql -e "CREATE USER 'app'@'%' IDENTIFIED BY '[REDACTED]'""#,
            ),
            (
                r#"await db.query("UPDATE users SET password = 'hunter2' WHERE id = 1")"#,
                r#"await db.query("UPDATE users SET password = '[REDACTED]' WHERE id = 1")"#,
            ),
            (
                r#"curl -d '{"username":"admin","password":"hunter2"}' https://api.test/login"#,
                r#"curl -d '{"username":"admin","password":"[REDACTED]"}' https://api.test/login"#,
            ),
            (r#"body: '{"apiKey":"abc123"}'"#, r#"body: '{"apiKey":"[REDACTED]"}'"#),
            (
                r#"test: ["CMD", "mysqladmin", "ping", "-uroot", "-psecret123"]"#,
                r#"test: ["CMD", "mysqladmin", "ping", "-uroot", "-p[REDACTED]"]"#,
            ),
            ("mariadb -uroot -phunter2", "mariadb -uroot -p[REDACTED]"),
            (
                r#"$m = new mysqli("localhost", "root", "hunter2", "app");"#,
                r#"$m = new mysqli("[REDACTED]", "[REDACTED]", "[REDACTED]", "[REDACTED]");"#,
            ),
            (
                r#"$pdo = new \PDO('mysql:host=db;dbname=app', 'root', 'hunter2');"#,
                r#"$pdo = new \PDO('[REDACTED]', '[REDACTED]', '[REDACTED]');"#,
            ),
            (
                r#"DriverManager.getConnection("jdbc:mysql://db/app", "root", "hunter2");"#,
                r#"DriverManager.getConnection("[REDACTED]", "[REDACTED]", "[REDACTED]");"#,
            ),
            (
                "docker login -u ci --password hunter2 registry.test",
                "docker login -u ci --password [REDACTED] registry.test",
            ),
            (
                "keytool -srcstorepass changeit -deststorepass changeit",
                "keytool -srcstorepass [REDACTED] -deststorepass [REDACTED]",
            ),
            ("redis-server --requirepass hunter2", "redis-server --requirepass [REDACTED]"),
            (
                "curl -H 'X-Api-Key: 3f9ad1c07be24e1d' https://api.test",
                "curl -H 'X-Api-Key: [REDACTED]' https://api.test",
            ),
            (
                "$config['encryption_key'] = '9fceb02d0ae598e95dc970b74767f193';",
                "$config['encryption_key'] = '[REDACTED]';",
            ),
            ("app.jwt.signing-key=abc123", "app.jwt.signing-key=[REDACTED]"),
            ("encryptionKey: 'my-passphrase'", "encryptionKey: '[REDACTED]'"),
            (r#"let k = "sk-ant-api03-AbCdEfGhIjKlMnOp";"#, r#"let k = "[REDACTED]";"#),
            ("ghp_0123456789abcdefABCDEF0123456789abcd", "[REDACTED]"),
            ("id AKIAIOSFODNN7EXAMPLE here", "id [REDACTED] here"),
            ("t = eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIn0.sig_abc", "t = [REDACTED]"),
            ("x = Zx9Qp2Lm8Rt4Vw6Yb1Nc3Kd5Hf7Jg0Ts", "x = [REDACTED]"),
            ("url = \"https://bob:s3cret@example.com/x\"", "url = \"https://bob:[REDACTED]@example.com/x\""),
            // stays: code that names a secret without giving it, a hash, a path, prose
            ("let tokens = lexer.tokens();", "let tokens = lexer.tokens();"),
            ("let password = read_password()?;", "let password = read_password()?;"),
            ("fn check(token: &str) -> bool {", "fn check(token: &str) -> bool {"),
            ("if a.password == b.password {", "if a.password == b.password {"),
            // too much, on purpose: a password field's other attributes, as its value= could be one
            (r#"<input type="password" name="pw">"#, r#"<input type="password" name="[REDACTED]">"#),
            ("primary_key: true", "primary_key: true"),
            ("bypass=1", "bypass=1"),
            ("commit 9fceb02d0ae598e95dc970b74767f19372d61af8", "commit 9fceb02d0ae598e95dc970b74767f19372d61af8"),
            ("import X from '../../components/Button2/Button';", "import X from '../../components/Button2/Button';"),
            ("the token's value isn't shown", "the token's value isn't shown"),
            ("password=", "password="),
            ("café — mot de passe: é😀", "café — mot de passe: é😀"),
        ];
        for (s, want) in cases {
            assert_eq!(line(s), want, "{s}");
        }
    }

    #[test]
    fn a_private_key_is_hidden_between_its_markers_or_on_its_line() {
        let lines =
            ["+-----BEGIN RSA PRIVATE KEY-----", "+MIIEowIBAAKCAQEA", "+-----END RSA PRIVATE KEY-----", " fn a() {}"];
        let want = ["+-----BEGIN RSA PRIVATE KEY-----", "+[REDACTED]", "+-----END RSA PRIVATE KEY-----", " fn a() {}"];
        assert_eq!(diff(lines), want);
        // a key on one line, in a service account's JSON: hidden, and the next line shown
        let json = [
            r#"+  "private_key": "-----BEGIN PRIVATE KEY-----\nMIIEvQ\n-----END PRIVATE KEY-----\n","#,
            r#"+  "client_email": "a@b.c","#,
        ];
        let want = [r#"+  "private_key": "[REDACTED]","#, r#"+  "client_email": "a@b.c","#];
        assert_eq!(diff(json), want);
        // code that looks for a key's marker hides nothing after it
        let code = [r#" if pem.starts_with("-----BEGIN PRIVATE KEY") {"#, " ok();"];
        assert_eq!(diff(code), code);
    }

    #[test]
    fn a_value_on_the_line_after_its_secret_name_is_hidden() {
        let k8s = ["+  - name: DB_PASSWORD", "+    value: hunter2", "+  - name: DB_HOST", "+    value: db"];
        let want = ["+  - name: DB_PASSWORD", "+    value: [REDACTED]", "+  - name: DB_HOST", "+    value: db"];
        assert_eq!(diff(k8s), want);
        let json = [r#"+  "name": "API_TOKEN","#, r#"+  "value": "abc""#];
        assert_eq!(diff(json), [r#"+  "name": "API_TOKEN","#, r#"+  "value": [REDACTED]"#]);
    }
}
