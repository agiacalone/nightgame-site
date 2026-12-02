//! The website's screens, from the game's own drawing code.
//!
//! Not part of Night Game: `scripts/game-dump.sh` in the site's repository
//! copies this file into a scratch copy of the game as a test-only module
//! of the `tui` crate. Each scene in the site's `scripts/scenes/` plays one
//! game of its seed with the computer managing both clubs, exactly as
//! `sim::game::new_game` plays it, and feeds the radio screen at each
//! decision point as the live screen does. At the scene's point it stops,
//! or plays the game out and hears the whole call, then takes its steps:
//! keys pressed on the radio, a theme worn, and `shot NAME WxH`, which
//! writes one frame's cells, drawn by `Radio::draw` as the game draws them,
//! to `$NG_OUT/NAME.json`. The game's own source is never changed.
//!
//! A scene is plain text, one step a line, `#` for a comment:
//!
//! ```text
//! seed 2026          the game
//! seat home          the club you manage: away, home or none
//! at 120             stop at decision point 120 and hear every line so far
//! at end             or play the game out and hear the whole call
//! key b              a key: a character, or Enter, Esc, Up, Down, Left,
//!                    Right, PageUp, PageDown, Home, End, Tab, F1
//! type warm Haldane  each character pressed in turn
//! theme Paper        wear a theme, by its name
//! nerd on            Nerd Font icons on or off
//! shot box 80x24     write the frame
//! ```

use crate::radio::Radio;
use ratatui::crossterm::event::KeyCode;
use ratatui::style::Color;
use sim::data::Data;
use sim::game::Side;
use sim::manage::{Computer, Manager, Order, Point, Stop, View};
use std::path::PathBuf;

fn out_dir() -> PathBuf {
    PathBuf::from(std::env::var_os("NG_OUT").expect("NG_OUT names the output folder"))
}

/// A colour as JSON: `"#rrggbb"`, a number for an indexed colour, `null`
/// for the terminal's own, or the colour's name.
fn col(c: Color) -> String {
    match c {
        Color::Rgb(r, g, b) => format!("\"#{r:02x}{g:02x}{b:02x}\""),
        Color::Reset => "null".into(),
        Color::Indexed(i) => format!("{i}"),
        other => esc(&format!("{other:?}")),
    }
}

/// A JSON string.
fn esc(s: &str) -> String {
    let mut o = String::from("\"");
    for ch in s.chars() {
        match ch {
            '"' => o.push_str("\\\""),
            '\\' => o.push_str("\\\\"),
            c if (c as u32) < 0x20 => o.push_str(&format!("\\u{:04x}", c as u32)),
            c => o.push(c),
        }
    }
    o.push('"');
    o
}

/// One frame, `w` by `h`, as JSON: the theme's ground and ink (for a cell
/// left in the terminal's own colours), then each row as cells of
/// `[symbol, fg, bg, modifier bits]`. Beside it, `NAME.txt`, the frame as
/// plain text, to read when choosing a scene's point.
fn shot(radio: &Radio, name: &str, w: u16, h: u16) {
    let mut term = ratatui::Terminal::new(ratatui::backend::TestBackend::new(w, h)).unwrap();
    term.draw(|f| radio.draw(f)).unwrap();
    let buf = term.backend().buffer().clone();
    let t = &crate::theme::themes()[radio.theme];
    let p = t.palette();
    let mut j = format!(
        "{{\"w\":{w},\"h\":{h},\"theme\":{},\"bg\":{},\"value\":{},\"rows\":[",
        esc(&t.name),
        col(p.bg),
        col(p.value)
    );
    let mut text = String::new();
    for y in 0..h {
        if y > 0 {
            j.push(',');
            text.push('\n');
        }
        j.push('[');
        for x in 0..w {
            if x > 0 {
                j.push(',');
            }
            let c = &buf[(x, y)];
            text.push_str(c.symbol());
            j.push_str(&format!(
                "[{},{},{},{}]",
                esc(c.symbol()),
                col(c.fg),
                col(c.bg),
                c.modifier.bits()
            ));
        }
        j.push(']');
    }
    j.push_str("]}\n");
    let out = out_dir();
    std::fs::create_dir_all(&out).unwrap();
    std::fs::write(out.join(format!("{name}.json")), j).unwrap();
    std::fs::write(out.join(format!("{name}.txt")), text + "\n").unwrap();
}

/// The radio fed as the live screen feeds it, the computer managing both
/// clubs: the same game `new_game` plays. Stops after point `at`, if any.
struct Booth {
    radio: Radio,
    at: Option<usize>,
    n: usize,
}

impl Manager for Booth {
    fn decide(&mut self, view: &View) -> Result<[Vec<Order>; 2], Stop> {
        self.radio.grow(view.events, view.at_bat);
        self.radio
            .set_dugout(crate::dugout::Dugout::from_view(view));
        if view.point != Point::BeforePitch {
            let side = view.batting as usize;
            self.radio.set_batter(view.lineups[side][view.due[side]]);
        }
        self.n += 1;
        if self.at == Some(self.n) {
            self.radio.tick(u64::MAX / 4);
            return Err(Stop);
        }
        Computer.decide(view)
    }
}

fn key_named(k: &str) -> KeyCode {
    match k {
        "Enter" => KeyCode::Enter,
        "Esc" => KeyCode::Esc,
        "Up" => KeyCode::Up,
        "Down" => KeyCode::Down,
        "Left" => KeyCode::Left,
        "Right" => KeyCode::Right,
        "PageUp" => KeyCode::PageUp,
        "PageDown" => KeyCode::PageDown,
        "Home" => KeyCode::Home,
        "End" => KeyCode::End,
        "Tab" => KeyCode::Tab,
        "F1" => KeyCode::F(1),
        "Space" => KeyCode::Char(' '),
        k if k.chars().count() == 1 => KeyCode::Char(k.chars().next().unwrap()),
        other => panic!("not a key: {other}"),
    }
}

fn size(s: &str) -> (u16, u16) {
    let (w, h) = s.split_once('x').expect("a size is WxH");
    (w.parse().unwrap(), h.parse().unwrap())
}

/// Plays one scene; returns what it did, one line a step.
fn play(name: &str, src: &str) -> String {
    let data = Data::builtin();
    let mut seed = 0u64;
    let mut seat = Some(Side::Home);
    let mut radio: Option<Radio> = None;
    let mut said = String::new();
    for (i, raw) in src.lines().enumerate() {
        let line = raw.split('#').next().unwrap().trim();
        if line.is_empty() {
            continue;
        }
        let (verb, rest) = line.split_once(' ').unwrap_or((line, ""));
        let bad = |why: &str| -> ! { panic!("{name}.scn line {}: {why}: {raw}", i + 1) };
        match verb {
            "seed" => seed = rest.parse().unwrap_or_else(|_| bad("not a seed")),
            "seat" => {
                seat = match rest {
                    "away" => Some(Side::Away),
                    "home" => Some(Side::Home),
                    "none" => None,
                    _ => bad("away, home or none"),
                }
            }
            "at" => {
                let mut r = Radio::live(crate::live::before_play(seed, &data), data.clone());
                r.can_order = seat.is_some();
                r.seat = seat;
                let at = if rest == "end" {
                    None
                } else {
                    Some(rest.parse().unwrap_or_else(|_| bad("a point or end")))
                };
                let mut booth = Booth { radio: r, at, n: 0 };
                let played = sim::game::play_managed(seed, &data, &mut booth);
                let mut r = booth.radio;
                if at.is_none() {
                    let record = played.expect("the computer plays the game out");
                    r.end(record, false);
                    r.tick(u64::MAX / 4);
                } else if booth.n < at.unwrap() {
                    bad("the game ended before that point");
                }
                said.push_str(&format!("at {rest}: {} lines heard\n", r.shown));
                radio = Some(r);
            }
            "key" => {
                let r = radio.as_mut().unwrap_or_else(|| bad("no game yet"));
                let flow = r.key(key_named(rest));
                said.push_str(&format!("key {rest}: {flow:?}\n"));
            }
            "type" => {
                let r = radio.as_mut().unwrap_or_else(|| bad("no game yet"));
                for c in rest.chars() {
                    r.key(KeyCode::Char(c));
                }
            }
            "theme" => {
                let r = radio.as_mut().unwrap_or_else(|| bad("no game yet"));
                r.theme = crate::theme::themes()
                    .iter()
                    .position(|t| t.name.eq_ignore_ascii_case(rest))
                    .unwrap_or_else(|| bad("no such theme"));
            }
            "nerd" => {
                let r = radio.as_mut().unwrap_or_else(|| bad("no game yet"));
                r.symbols = crate::symbols::Symbols::new(rest == "on");
            }
            "shot" => {
                let r = radio.as_ref().unwrap_or_else(|| bad("no game yet"));
                let (n, s) = rest.split_once(' ').unwrap_or_else(|| bad("shot NAME WxH"));
                let (w, h) = size(s);
                shot(r, n, w, h);
                said.push_str(&format!("shot {n} {w}x{h}\n"));
            }
            _ => bad("not a step"),
        }
    }
    said
}

/// Every scene in `$NG_SCENES`, played; its record kept beside its
/// frames. Does nothing unless asked.
#[test]
fn site_dump() {
    let Some(scenes) = std::env::var_os("NG_SCENES") else {
        return;
    };
    let out = out_dir();
    std::fs::create_dir_all(&out).unwrap();
    let mut files: Vec<PathBuf> = std::fs::read_dir(&scenes)
        .unwrap()
        .map(|e| e.unwrap().path())
        .filter(|p| p.extension().is_some_and(|e| e == "scn"))
        .collect();
    files.sort();
    for f in files {
        let name = f.file_stem().unwrap().to_string_lossy().to_string();
        let src = std::fs::read_to_string(&f).unwrap();
        std::fs::write(out.join(format!("{name}.log")), play(&name, &src)).unwrap();
    }
}
