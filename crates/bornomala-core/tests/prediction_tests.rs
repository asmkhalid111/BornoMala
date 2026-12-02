use bornomala_core::prediction::NextWordModel;

const FIXTURE: &[u8] = include_bytes!("fixtures/next-word-fixture.json");

#[test]
fn ranks_trigrams_and_breaks_equal_scores_in_word_order() {
    let model = NextWordModel::from_reader(FIXTURE).unwrap();
    assert_eq!(model.suggest(&["<s>", "আমি"]), ["কাল", "আজ", "আমি"]);
    assert_eq!(model.suggest(&["আমি"]), ["আজ", "কাল", "আমি"]);
    assert_eq!(model.suggest(&["বাদ", "আমি", "কাল"]), ["যাই", "বাড়ি", "আমি"]);
}

#[test]
fn backs_off_for_absent_contexts_and_maps_unknown_words() {
    let model = NextWordModel::from_reader(FIXTURE).unwrap();
    assert_eq!(model.suggest(&["আমি", "এখন"]), model.suggest(&[]));
    assert_eq!(model.suggest(&["কাল", "আজ"]), model.suggest(&["আজ"]));
    assert_eq!(model.suggest(&["অদেখা"]), ["যাই", "আমি", "আজ"]);
}

#[test]
fn rejects_invalid_resources_before_suggesting() {
    for json in [
        r#"{"version":2,"vocabulary":["আজ"],"predictions":{"":["আজ"]}}"#,
        r#"{"version":1,"vocabulary":["আজ"],"predictions":{}}"#,
        r#"{"version":1,"vocabulary":["আজ"],"predictions":{"":["<unk>"]}}"#,
        r#"{"version":1,"vocabulary":["আজ","কাল"],"predictions":{"":["আজ","আজ"]}}"#,
        r#"{"version":1,"vocabulary":["আজ"],"predictions":{"":["আজ"],"অদেখা":["আজ"]}}"#,
    ] {
        assert!(NextWordModel::from_reader(json.as_bytes()).is_err());
    }
    assert!(NextWordModel::from_reader(&b"{"[..]).is_err());
}
