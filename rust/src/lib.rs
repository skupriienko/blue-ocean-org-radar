#![forbid(unsafe_code)]

use std::cmp::Ordering;
use std::collections::{BTreeMap, BTreeSet};

use crate::json::JsonValue;

pub mod json {
    use std::collections::BTreeMap;

    #[derive(Debug, Clone, PartialEq)]
    pub enum JsonValue {
        Null,
        Bool(bool),
        Int(i64),
        Float(f64),
        Str(String),
        Array(Vec<JsonValue>),
        Object(BTreeMap<String, JsonValue>),
    }

    impl JsonValue {
        pub fn as_str(&self) -> Option<&str> {
            match self {
                JsonValue::Str(s) => Some(s.as_str()),
                _ => None,
            }
        }

        pub fn as_bool(&self) -> Option<bool> {
            match self {
                JsonValue::Bool(b) => Some(*b),
                _ => None,
            }
        }

        pub fn as_f64(&self) -> Option<f64> {
            match self {
                JsonValue::Float(f) => Some(*f),
                JsonValue::Int(i) => Some(*i as f64),
                _ => None,
            }
        }

        pub fn as_i64(&self) -> Option<i64> {
            match self {
                JsonValue::Int(i) => Some(*i),
                JsonValue::Float(f) if f.is_finite() && f.fract() == 0.0 => Some(*f as i64),
                _ => None,
            }
        }

        pub fn as_array(&self) -> Option<&[JsonValue]> {
            match self {
                JsonValue::Array(a) => Some(a.as_slice()),
                _ => None,
            }
        }

        pub fn as_object(&self) -> Option<&BTreeMap<String, JsonValue>> {
            match self {
                JsonValue::Object(m) => Some(m),
                _ => None,
            }
        }

        pub fn to_json_string(&self) -> String {
            let mut out = String::new();
            self.write_json(&mut out);
            out
        }

        fn write_json(&self, out: &mut String) {
            match self {
                JsonValue::Null => out.push_str("null"),
                JsonValue::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
                JsonValue::Int(i) => out.push_str(&format!("{i}")),
                JsonValue::Float(n) => {
                    if !n.is_finite() {
                        out.push_str("null");
                    } else if *n == 0.0 {
                        out.push_str("0.0");
                    } else {
                        let s = format!("{n}");
                        out.push_str(&s);
                        if !s.contains('.') && !s.contains('e') && !s.contains('E') {
                            out.push_str(".0");
                        }
                    }
                }
                JsonValue::Str(s) => write_escaped_str(s, out),
                JsonValue::Array(arr) => {
                    out.push('[');
                    for (i, item) in arr.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        item.write_json(out);
                    }
                    out.push(']');
                }
                JsonValue::Object(map) => {
                    out.push('{');
                    for (i, (k, v)) in map.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        write_escaped_str(k, out);
                        out.push(':');
                        v.write_json(out);
                    }
                    out.push('}');
                }
            }
        }
    }

    fn write_escaped_str(s: &str, out: &mut String) {
        out.push('"');
        for ch in s.chars() {
            match ch {
                '"' => out.push_str("\\\""),
                '\\' => out.push_str("\\\\"),
                '\n' => out.push_str("\\n"),
                '\r' => out.push_str("\\r"),
                '\t' => out.push_str("\\t"),
                c if (c as u32) < 0x20 => {
                    out.push_str(&format!("\\u{:04x}", c as u32));
                }
                c => out.push(c),
            }
        }
        out.push('"');
    }

    struct Parser<'a> {
        bytes: &'a [u8],
        pos: usize,
    }

    impl<'a> Parser<'a> {
        fn new(src: &'a str) -> Self {
            Self {
                bytes: src.as_bytes(),
                pos: 0,
            }
        }

        fn skip_ws(&mut self) {
            while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_whitespace() {
                self.pos += 1;
            }
        }

        fn peek(&mut self) -> Option<u8> {
            self.skip_ws();
            self.bytes.get(self.pos).copied()
        }

        fn parse_value(&mut self) -> Result<JsonValue, String> {
            match self.peek() {
                Some(b'n') => self.parse_null(),
                Some(b't') | Some(b'f') => self.parse_bool(),
                Some(b'"') => self.parse_string().map(JsonValue::Str),
                Some(b'[') => self.parse_array(),
                Some(b'{') => self.parse_object(),
                Some(b'-') | Some(b'0'..=b'9') => self.parse_number(),
                Some(ch) => Err(format!("Unexpected byte '{}' at {}", ch as char, self.pos)),
                None => Err("Unexpected end of JSON input".to_string()),
            }
        }

        fn parse_null(&mut self) -> Result<JsonValue, String> {
            if self.bytes[self.pos..].starts_with(b"null") {
                self.pos += 4;
                Ok(JsonValue::Null)
            } else {
                Err("Invalid null literal".to_string())
            }
        }

        fn parse_bool(&mut self) -> Result<JsonValue, String> {
            if self.bytes[self.pos..].starts_with(b"true") {
                self.pos += 4;
                Ok(JsonValue::Bool(true))
            } else if self.bytes[self.pos..].starts_with(b"false") {
                self.pos += 5;
                Ok(JsonValue::Bool(false))
            } else {
                Err("Invalid boolean literal".to_string())
            }
        }

        fn parse_string(&mut self) -> Result<String, String> {
            if self.bytes.get(self.pos) != Some(&b'"') {
                return Err("Expected '\"'".to_string());
            }
            self.pos += 1;
            let mut out = String::new();
            while self.pos < self.bytes.len() {
                let b = self.bytes[self.pos];
                if b == b'"' {
                    self.pos += 1;
                    return Ok(out);
                }
                if b == b'\\' {
                    self.pos += 1;
                    let esc = *self
                        .bytes
                        .get(self.pos)
                        .ok_or_else(|| "Unterminated escape".to_string())?;
                    self.pos += 1;
                    match esc {
                        b'"' => out.push('"'),
                        b'\\' => out.push('\\'),
                        b'/' => out.push('/'),
                        b'b' => out.push('\u{0008}'),
                        b'f' => out.push('\u{000C}'),
                        b'n' => out.push('\n'),
                        b'r' => out.push('\r'),
                        b't' => out.push('\t'),
                        b'u' => {
                            if self.pos + 4 > self.bytes.len() {
                                return Err("Invalid \\u escape".to_string());
                            }
                            let hex = std::str::from_utf8(&self.bytes[self.pos..self.pos + 4])
                                .map_err(|_| "Invalid UTF-8 in \\u escape".to_string())?;
                            let code = u32::from_str_radix(hex, 16)
                                .map_err(|_| "Invalid hex in \\u escape".to_string())?;
                            self.pos += 4;
                            if (0xD800..=0xDBFF).contains(&code) {
                                if self.pos + 6 <= self.bytes.len()
                                    && &self.bytes[self.pos..self.pos + 2] == b"\\u"
                                {
                                    let low_hex = std::str::from_utf8(
                                        &self.bytes[self.pos + 2..self.pos + 6],
                                    )
                                    .map_err(|_| "Invalid UTF-8 in surrogate".to_string())?;
                                    let low = u32::from_str_radix(low_hex, 16)
                                        .map_err(|_| "Invalid hex in surrogate".to_string())?;
                                    if (0xDC00..=0xDFFF).contains(&low) {
                                        self.pos += 6;
                                        let combined =
                                            0x10000 + (((code - 0xD800) << 10) | (low - 0xDC00));
                                        let ch = char::from_u32(combined)
                                            .ok_or_else(|| "Invalid surrogate pair".to_string())?;
                                        out.push(ch);
                                        continue;
                                    }
                                }
                                return Err("Unpaired high surrogate".to_string());
                            }
                            let ch = char::from_u32(code)
                                .ok_or_else(|| "Invalid codepoint".to_string())?;
                            out.push(ch);
                        }
                        other => return Err(format!("Invalid escape \\{}", other as char)),
                    }
                } else {
                    let rest = std::str::from_utf8(&self.bytes[self.pos..])
                        .map_err(|_| "Invalid UTF-8 in string".to_string())?;
                    let ch = rest.chars().next().ok_or_else(|| "EOF".to_string())?;
                    out.push(ch);
                    self.pos += ch.len_utf8();
                }
            }
            Err("Unterminated string".to_string())
        }

        fn parse_number(&mut self) -> Result<JsonValue, String> {
            let start = self.pos;
            if self.bytes.get(self.pos) == Some(&b'-') {
                self.pos += 1;
            }
            let mut is_float = false;
            while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_digit() {
                self.pos += 1;
            }
            if self.bytes.get(self.pos) == Some(&b'.') {
                is_float = true;
                self.pos += 1;
                while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_digit() {
                    self.pos += 1;
                }
            }
            if matches!(self.bytes.get(self.pos), Some(b'e') | Some(b'E')) {
                is_float = true;
                self.pos += 1;
                if matches!(self.bytes.get(self.pos), Some(b'+') | Some(b'-')) {
                    self.pos += 1;
                }
                while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_digit() {
                    self.pos += 1;
                }
            }
            let s = std::str::from_utf8(&self.bytes[start..self.pos])
                .map_err(|_| "Invalid UTF-8 in number".to_string())?;
            if is_float {
                let f: f64 = s.parse().map_err(|_| format!("Invalid float: {s}"))?;
                Ok(JsonValue::Float(f))
            } else if let Ok(i) = s.parse::<i64>() {
                Ok(JsonValue::Int(i))
            } else {
                let f: f64 = s.parse().map_err(|_| format!("Invalid number: {s}"))?;
                Ok(JsonValue::Float(f))
            }
        }

        fn parse_array(&mut self) -> Result<JsonValue, String> {
            self.pos += 1;
            let mut items = Vec::new();
            if self.peek() == Some(b']') {
                self.pos += 1;
                return Ok(JsonValue::Array(items));
            }
            loop {
                items.push(self.parse_value()?);
                match self.peek() {
                    Some(b',') => self.pos += 1,
                    Some(b']') => {
                        self.pos += 1;
                        return Ok(JsonValue::Array(items));
                    }
                    _ => return Err("Expected ',' or ']' in array".to_string()),
                }
            }
        }

        fn parse_object(&mut self) -> Result<JsonValue, String> {
            self.pos += 1;
            let mut map = BTreeMap::new();
            if self.peek() == Some(b'}') {
                self.pos += 1;
                return Ok(JsonValue::Object(map));
            }
            loop {
                if self.peek() != Some(b'"') {
                    return Err("Expected string key in object".to_string());
                }
                let key = self.parse_string()?;
                if self.peek() != Some(b':') {
                    return Err("Expected ':' after object key".to_string());
                }
                self.pos += 1;
                let val = self.parse_value()?;
                map.insert(key, val);
                match self.peek() {
                    Some(b',') => self.pos += 1,
                    Some(b'}') => {
                        self.pos += 1;
                        return Ok(JsonValue::Object(map));
                    }
                    _ => return Err("Expected ',' or '}' in object".to_string()),
                }
            }
        }
    }

    pub fn parse_json(src: &str) -> Result<JsonValue, String> {
        let mut p = Parser::new(src);
        let val = p.parse_value()?;
        p.skip_ws();
        if p.pos != p.bytes.len() {
            return Err("Trailing characters after JSON value".to_string());
        }
        Ok(val)
    }
}

fn round2(v: f64) -> f64 {
    (v * 100.0).round() / 100.0
}

fn round4(v: f64) -> f64 {
    (v * 10000.0).round() / 10000.0
}

fn obj(pairs: Vec<(&str, JsonValue)>) -> JsonValue {
    let mut m = BTreeMap::new();
    for (k, v) in pairs {
        m.insert(k.to_string(), v);
    }
    JsonValue::Object(m)
}

pub fn ok_response(result: JsonValue) -> JsonValue {
    obj(vec![("ok", JsonValue::Bool(true)), ("result", result)])
}

pub fn err_response(msg: &str) -> JsonValue {
    obj(vec![
        ("ok", JsonValue::Bool(false)),
        ("error", JsonValue::Str(msg.to_string())),
    ])
}

fn extract_features(map: &BTreeMap<String, JsonValue>) -> BTreeMap<String, f64> {
    let mut out = BTreeMap::new();
    let feats = map.get("features").and_then(JsonValue::as_object).unwrap_or(map);
    for (k, v) in feats {
        if k == "name" {
            continue;
        }
        if let Some(num) = v.as_f64() {
            let norm_k = k.trim().to_lowercase();
            if !norm_k.is_empty() {
                out.insert(norm_k, num.clamp(0.0, 10.0));
            }
        }
    }
    out
}

pub fn analyze_errc_canvas(payload: &BTreeMap<String, JsonValue>) -> JsonValue {
    let our_map = payload
        .get("our_profile")
        .and_then(JsonValue::as_object)
        .cloned()
        .unwrap_or_default();
    let our_feats = extract_features(&our_map);

    let comp_arr = payload
        .get("competitors")
        .and_then(JsonValue::as_array)
        .unwrap_or(&[]);

    let mut all_keys: BTreeSet<String> = our_feats.keys().cloned().collect();
    let mut comp_profiles: Vec<(String, BTreeMap<String, f64>)> = Vec::new();
    for (idx, item) in comp_arr.iter().enumerate() {
        let Some(m) = item.as_object() else {
            continue;
        };
        let name = m
            .get("name")
            .and_then(JsonValue::as_str)
            .map(str::to_string)
            .unwrap_or_else(|| format!("competitor_{idx}"));
        let feats = extract_features(m);
        for k in feats.keys() {
            all_keys.insert(k.clone());
        }
        comp_profiles.push((name, feats));
    }

    let mut comp_sims: Vec<JsonValue> = Vec::new();
    let mut sum_cos = 0.0;
    let mut sum_jaccard = 0.0;
    let our_active: BTreeSet<String> = our_feats
        .iter()
        .filter(|(_, v)| **v > 0.0)
        .map(|(k, _)| k.clone())
        .collect();
    let our_norm: f64 = our_feats.values().map(|v| v * v).sum::<f64>().sqrt();

    for (cname, cfeats) in &comp_profiles {
        let mut dot = 0.0;
        let mut c_norm_sq = 0.0;
        for k in &all_keys {
            let ov = *our_feats.get(k).unwrap_or(&0.0);
            let cv = *cfeats.get(k).unwrap_or(&0.0);
            dot += ov * cv;
            c_norm_sq += cv * cv;
        }
        let c_norm = c_norm_sq.sqrt();
        let cos = if our_norm == 0.0 || c_norm == 0.0 {
            0.0
        } else {
            (dot / (our_norm * c_norm)).clamp(0.0, 1.0)
        };
        let c_active: BTreeSet<String> = cfeats
            .iter()
            .filter(|(_, v)| **v > 0.0)
            .map(|(k, _)| k.clone())
            .collect();
        let union_cnt = our_active.union(&c_active).count();
        let jac = if union_cnt == 0 {
            0.0
        } else {
            our_active.intersection(&c_active).count() as f64 / union_cnt as f64
        };
        sum_cos += cos;
        sum_jaccard += jac;
        comp_sims.push(obj(vec![
            ("name", JsonValue::Str(cname.clone())),
            ("cosine_similarity", JsonValue::Float(round4(cos))),
            ("jaccard_similarity", JsonValue::Float(round4(jac))),
        ]));
    }

    let comp_count = comp_profiles.len();
    let mean_cos = if comp_count == 0 {
        0.0
    } else {
        sum_cos / comp_count as f64
    };
    let mean_jaccard = if comp_count == 0 {
        0.0
    } else {
        sum_jaccard / comp_count as f64
    };

    let mut eliminate: Vec<JsonValue> = Vec::new();
    let mut reduce: Vec<JsonValue> = Vec::new();
    let mut raise: Vec<JsonValue> = Vec::new();
    let mut create: Vec<JsonValue> = Vec::new();

    for k in &all_keys {
        let our_v = *our_feats.get(k).unwrap_or(&0.0);
        let comp_avg = if comp_count == 0 {
            0.0
        } else {
            comp_profiles
                .iter()
                .map(|(_, f)| *f.get(k).unwrap_or(&0.0))
                .sum::<f64>()
                / comp_count as f64
        };
        if comp_avg >= 6.0 && our_v == 0.0 {
            eliminate.push(JsonValue::Str(k.clone()));
        } else if our_v > 0.0 && comp_avg >= 7.0 && (our_v - comp_avg).abs() <= 1.5 {
            reduce.push(JsonValue::Str(k.clone()));
        } else if our_v >= 5.0 && comp_avg == 0.0 {
            create.push(JsonValue::Str(k.clone()));
        } else if our_v > comp_avg + 1.5 && comp_avg > 0.0 {
            raise.push(JsonValue::Str(k.clone()));
        }
    }

    let crowding = round2((mean_cos * 100.0).clamp(0.0, 100.0));
    let differentiation = round2((100.0 - crowding).clamp(0.0, 100.0));

    obj(vec![
        ("competitor_count", JsonValue::Int(comp_count as i64)),
        ("red_ocean_crowding_0_100", JsonValue::Float(crowding)),
        (
            "blue_ocean_differentiation_0_100",
            JsonValue::Float(differentiation),
        ),
        ("mean_jaccard", JsonValue::Float(round4(mean_jaccard))),
        ("eliminate", JsonValue::Array(eliminate)),
        ("reduce", JsonValue::Array(reduce)),
        ("raise", JsonValue::Array(raise)),
        ("create", JsonValue::Array(create)),
        ("competitor_similarities", JsonValue::Array(comp_sims)),
        ("backend", JsonValue::Str("rust".to_string())),
    ])
}

pub fn scan_shoshin_outliers(payload: &BTreeMap<String, JsonValue>) -> JsonValue {
    let records = payload
        .get("records")
        .and_then(JsonValue::as_array)
        .unwrap_or(&[]);
    let max_rate = payload
        .get("max_rate")
        .and_then(JsonValue::as_f64)
        .unwrap_or(0.02)
        .clamp(0.0, 1.0);
    let sev_thresh = payload
        .get("severity_threshold")
        .and_then(JsonValue::as_f64)
        .unwrap_or(0.75)
        .clamp(0.0, 1.0);

    let mut total: usize = 0;
    let mut sum_sent: f64 = 0.0;
    let mut raw_outliers: Vec<(f64, String, f64, f64, String)> = Vec::new();

    for (idx, item) in records.iter().enumerate() {
        let Some(m) = item.as_object() else {
            continue;
        };
        total += 1;
        let id = m
            .get("id")
            .and_then(JsonValue::as_str)
            .map(str::to_string)
            .unwrap_or_else(|| format!("rec_{idx}"));
        let sent = m
            .get("sentiment_score")
            .and_then(JsonValue::as_f64)
            .unwrap_or(0.0)
            .clamp(-1.0, 1.0);
        let sev = m
            .get("severity")
            .and_then(JsonValue::as_f64)
            .unwrap_or(0.0)
            .clamp(0.0, 1.0);
        let churn = m
            .get("churn_risk")
            .and_then(JsonValue::as_f64)
            .unwrap_or(0.0)
            .clamp(0.0, 1.0);
        let text = m
            .get("text")
            .and_then(JsonValue::as_str)
            .unwrap_or("")
            .to_string();

        sum_sent += sent;
        if sent <= -0.5 && (sev >= sev_thresh || churn >= sev_thresh) {
            raw_outliers.push((sev.max(churn), id, sent, churn, text));
        }
    }

    raw_outliers.sort_by(|a, b| {
        b.0.partial_cmp(&a.0)
            .unwrap_or(Ordering::Equal)
            .then_with(|| a.1.cmp(&b.1))
    });

    let mean_sentiment = if total == 0 {
        0.0
    } else {
        sum_sent / total as f64
    };
    let outlier_count = raw_outliers.len();
    let outlier_rate = if total == 0 {
        0.0
    } else {
        outlier_count as f64 / total as f64
    };
    let rare_outlier_alert =
        outlier_count > 0 && (outlier_rate <= max_rate || mean_sentiment > 0.0);

    let outliers_json: Vec<JsonValue> = raw_outliers
        .into_iter()
        .map(|(sev, id, sent, churn, text)| {
            obj(vec![
                ("id", JsonValue::Str(id)),
                ("sentiment_score", JsonValue::Float(round4(sent))),
                ("severity", JsonValue::Float(round4(sev))),
                ("churn_risk", JsonValue::Float(round4(churn))),
                ("text", JsonValue::Str(text)),
            ])
        })
        .collect();

    obj(vec![
        ("total_records", JsonValue::Int(total as i64)),
        ("mean_sentiment", JsonValue::Float(round4(mean_sentiment))),
        ("outlier_count", JsonValue::Int(outlier_count as i64)),
        ("outlier_rate", JsonValue::Float(round4(outlier_rate))),
        ("rare_outlier_alert", JsonValue::Bool(rare_outlier_alert)),
        ("outliers", JsonValue::Array(outliers_json)),
        ("backend", JsonValue::Str("rust".to_string())),
    ])
}

pub fn score_luhmann_autopoiesis(payload: &BTreeMap<String, JsonValue>) -> JsonValue {
    let msgs = payload
        .get("messages")
        .and_then(JsonValue::as_array)
        .unwrap_or(&[]);

    let mut topic_counts: BTreeMap<String, usize> = BTreeMap::new();
    let mut parsed_msgs: Vec<(String, String, f64, String)> = Vec::new();

    for (idx, item) in msgs.iter().enumerate() {
        if let Some(m) = item.as_object() {
            let id = m
                .get("id")
                .and_then(JsonValue::as_str)
                .map(str::to_string)
                .unwrap_or_else(|| format!("msg_{idx}"));
            let topic = m
                .get("topic")
                .and_then(JsonValue::as_str)
                .unwrap_or("general")
                .trim()
                .to_lowercase();
            let urgency = m
                .get("urgency")
                .and_then(JsonValue::as_f64)
                .unwrap_or(0.5)
                .clamp(0.0, 1.0);
            let text = m
                .get("text")
                .and_then(JsonValue::as_str)
                .unwrap_or("")
                .trim()
                .to_string();
            *topic_counts.entry(topic.clone()).or_insert(0) += 1;
            parsed_msgs.push((id, topic, urgency, text));
        } else if let Some(s) = item.as_str() {
            let id = format!("msg_{idx}");
            let topic = "general".to_string();
            *topic_counts.entry(topic.clone()).or_insert(0) += 1;
            parsed_msgs.push((id, topic, 0.5, s.trim().to_string()));
        }
    }

    let msg_count = parsed_msgs.len();
    let unique_topics = topic_counts.len();
    let coupled_msgs = parsed_msgs
        .iter()
        .filter(|(_, t, _, _)| topic_counts.get(t).copied().unwrap_or(0) >= 2)
        .count();

    let coupling_index = if msg_count == 0 {
        0.0
    } else {
        (coupled_msgs as f64 / msg_count as f64).clamp(0.0, 1.0)
    };
    let autopoiesis_score = round2(coupling_index * 100.0);

    let daily_signal = parsed_msgs
        .iter()
        .max_by(|a, b| {
            let sa = a.2 + (topic_counts.get(&a.1).copied().unwrap_or(1) as f64 * 0.05);
            let sb = b.2 + (topic_counts.get(&b.1).copied().unwrap_or(1) as f64 * 0.05);
            sa.partial_cmp(&sb)
                .unwrap_or(Ordering::Equal)
                .then_with(|| b.0.cmp(&a.0))
        })
        .map(|(id, topic, urgency, text)| {
            obj(vec![
                ("id", JsonValue::Str(id.clone())),
                ("topic", JsonValue::Str(topic.clone())),
                ("urgency", JsonValue::Float(round4(*urgency))),
                ("summary", JsonValue::Str(text.clone())),
            ])
        })
        .unwrap_or(JsonValue::Null);

    obj(vec![
        ("message_count", JsonValue::Int(msg_count as i64)),
        ("unique_topics", JsonValue::Int(unique_topics as i64)),
        (
            "topic_coupling_index",
            JsonValue::Float(round4(coupling_index)),
        ),
        (
            "autopoiesis_score_0_100",
            JsonValue::Float(autopoiesis_score),
        ),
        ("daily_signal", daily_signal),
        ("backend", JsonValue::Str("rust".to_string())),
    ])
}

pub fn dispatch_request(req: &JsonValue) -> JsonValue {
    let Some(map) = req.as_object() else {
        return err_response("Request must be a JSON object");
    };
    let Some(op) = map.get("op").and_then(JsonValue::as_str) else {
        return err_response("Missing string field 'op'");
    };
    let empty_payload = BTreeMap::new();
    let payload = map
        .get("payload")
        .and_then(JsonValue::as_object)
        .unwrap_or(&empty_payload);

    match op {
        "ping" => ok_response(obj(vec![
            ("pong", JsonValue::Bool(true)),
            ("worker", JsonValue::Str("blue-ocean-worker".to_string())),
            ("forbid_unsafe", JsonValue::Bool(true)),
        ])),
        "analyze_errc_canvas" => ok_response(analyze_errc_canvas(payload)),
        "scan_shoshin_outliers" => ok_response(scan_shoshin_outliers(payload)),
        "score_luhmann_autopoiesis" => ok_response(score_luhmann_autopoiesis(payload)),
        other => err_response(&format!("Unknown op '{other}'")),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::json::parse_json;

    #[test]
    fn test_ping() {
        let req = parse_json(r#"{"op":"ping","payload":{}}"#).unwrap();
        let resp = dispatch_request(&req);
        assert_eq!(resp.as_object().unwrap().get("ok"), Some(&JsonValue::Bool(true)));
    }

    #[test]
    fn test_errc_canvas() {
        let req = parse_json(
            r#"{"op":"analyze_errc_canvas","payload":{"our_profile":{"features":{"zero_deps":9,"rust_core":8,"legacy_ui":0}},"competitors":[{"name":"CompA","features":{"legacy_ui":8,"zero_deps":0}}]}}"#,
        )
        .unwrap();
        let res = dispatch_request(&req).as_object().unwrap().get("result").unwrap().as_object().unwrap().clone();
        assert_eq!(res.get("blue_ocean_differentiation_0_100"), Some(&JsonValue::Float(100.0)));
        assert_eq!(res.get("eliminate"), Some(&JsonValue::Array(vec![JsonValue::Str("legacy_ui".to_string())])));
    }

    #[test]
    fn test_shoshin_and_luhmann() {
        let mut recs = Vec::new();
        for i in 0..99 {
            recs.push(format!(r#"{{"id":"ok_{i}","sentiment_score":0.8,"severity":0.1,"churn_risk":0.1}}"#));
        }
        recs.push(r#"{"id":"churn_1","sentiment_score":-0.9,"severity":0.95,"churn_risk":0.9,"text":"Cancelling enterprise contract"}"#.to_string());
        let shoshin_json = format!(r#"{{"op":"scan_shoshin_outliers","payload":{{"records":[{}]}}}}"#, recs.join(","));
        let s_req = parse_json(&shoshin_json).unwrap();
        let s_res = dispatch_request(&s_req).as_object().unwrap().get("result").unwrap().as_object().unwrap().clone();
        assert_eq!(s_res.get("outlier_count"), Some(&JsonValue::Int(1)));
        assert_eq!(s_res.get("rare_outlier_alert"), Some(&JsonValue::Bool(true)));

        let l_req = parse_json(
            r#"{"op":"score_luhmann_autopoiesis","payload":{"messages":[{"id":"m1","topic":"latency","urgency":0.4,"text":"p99 up"},{"id":"m2","topic":"latency","urgency":0.9,"text":"p99 spike in eu-west"}]}}"#,
        )
        .unwrap();
        let l_res = dispatch_request(&l_req).as_object().unwrap().get("result").unwrap().as_object().unwrap().clone();
        assert_eq!(l_res.get("autopoiesis_score_0_100"), Some(&JsonValue::Float(100.0)));
    }
}
