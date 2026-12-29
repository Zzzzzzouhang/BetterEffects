//! Pictures of the page About, without the rest of the program.
#![allow(dead_code)]
pub mod i18n { pub fn tr(en: &str) -> &str { bae_ui::i18n::tr(en) } }
pub mod updates { pub const CHECK_NOW: &str = "updates.check_now"; }
pub mod workspace { pub fn about_version() -> String { bae_platform::version_line() } }
#[path = "../../apps/bae/src/ui/downloads.rs"] pub mod downloads;
#[path = "../../apps/bae/src/ui/about.rs"] pub mod about;
pub mod ui { pub use crate::{about, downloads}; }
#[test]
fn pictures() {
    bae_i18n::register(ui::about::ZH); bae_i18n::register(ui::downloads::ZH);
    bae_i18n::register(&[("Author", "作者"), ("Check for Updates...", "检查更新...")]);
    let out = std::env::var("PICS").unwrap();
    for (name, lang, scale, width, height) in [("zh100", bae_ui::i18n::Lang::Zh, 1.0, 584.0, 757.0), ("zh150", bae_ui::i18n::Lang::Zh, 1.5, 584.0, 757.0), ("en100", bae_ui::i18n::Lang::En, 1.0, 584.0, 757.0), ("zhnarrow", bae_ui::i18n::Lang::Zh, 1.0, 400.0, 860.0), ("ennarrow", bae_ui::i18n::Lang::En, 1.0, 400.0, 900.0), ("enhover", bae_ui::i18n::Lang::En, 2.0, 584.0, 757.0)] {
        bae_ui::i18n::set_lang(lang);
        let mut page = ui::about::page();
        let mut h = egui_kittest::Harness::builder().with_size(egui::vec2(width + 24.0, height + 24.0)).with_pixels_per_point(scale).wgpu().build_ui(move |ui| {
            ui.painter().rect_filled(ui.ctx().content_rect(), 0.0, egui::Color32::from_rgb(0x1d, 0x1d, 0x1d));
            let r = egui::Rect::from_min_size(egui::pos2(12.0, 12.0), egui::vec2(width, height));
            let mut c = ui.new_child(egui::UiBuilder::new().max_rect(r));
            egui::ScrollArea::vertical().auto_shrink([false, false]).show(&mut c, |ui| { ui.spacing_mut().item_spacing = egui::vec2(8.0, 6.0); page(ui); });
        });
        fonts(&h.ctx); bae_ui::theme::apply(&h.ctx);
        h.run_steps(3);
        if name == "enhover" { use egui_kittest::kittest::Queryable as _; h.get_by_label("Website").hover(); h.run_steps(20); }
        h.render().unwrap().save(format!("{out}/{name}.png")).unwrap();
    }
}

fn fonts(ctx: &egui::Context) {
    let mut d = egui::FontDefinitions::empty();
    for (family, file) in [(egui::FontFamily::Proportional, "Regular"), (egui::FontFamily::Monospace, "Regular"), (egui::FontFamily::Name("ui-bold".into()), "Bold")] {
        let bytes = std::fs::read(format!("/usr/share/fonts/opentype/noto/NotoSansCJK-{file}.ttc")).unwrap();
        let mut data = egui::FontData::from_owned(bytes); data.index = 2;
        d.font_data.insert(file.into(), data.into()); d.families.entry(family).or_default().push(file.into());
    }
    ctx.set_fonts(d);
}
