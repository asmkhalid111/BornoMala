//! Offline next-word lookup. The research exporter ranks the KenLM model once
//! so prediction needs at most two context lookups and one default lookup.

use serde::Deserialize;
use std::collections::{HashMap, HashSet};
use std::io::{self, BufReader, Read};

const MAX_SUGGESTIONS: usize = 3;
const START: &str = "<s>";
const UNKNOWN: &str = "<unk>";
const END: &str = "</s>";

#[derive(Deserialize)]
struct ExportedModel {
    version: u32,
    vocabulary: HashSet<String>,
    predictions: HashMap<String, Vec<String>>,
}

pub struct NextWordModel {
    data: ExportedModel,
}

impl NextWordModel {
    /// Load an exported model before enabling prediction.
    pub fn from_reader(reader: impl Read) -> io::Result<Self> {
        let data: ExportedModel = serde_json::from_reader(BufReader::new(reader))?;
        let valid_word = |word: &str| {
            !word.is_empty()
                && !word.chars().any(char::is_whitespace)
                && !matches!(word, START | UNKNOWN | END)
        };
        let width = data.vocabulary.len().min(MAX_SUGGESTIONS);
        let model = Self { data };
        if model.data.version != 1
            || width == 0
            || !model.data.vocabulary.iter().all(|word| valid_word(word))
            || !model.data.predictions.contains_key("")
            || model.data.predictions.iter().any(|(context, words)| {
                context.split(' ').count() > 2
                    || (!context.is_empty()
                        && context.split(' ').any(|word| !model.is_history_word(word)))
                    || words.len() != width
                    || words.iter().enumerate().any(|(index, word)| {
                        !model.data.vocabulary.contains(word) || words[..index].contains(word)
                    })
            })
        {
            return Err(io::Error::new(
                io::ErrorKind::InvalidData,
                "invalid next-word model",
            ));
        }
        Ok(model)
    }

    /// Return up to three words for normalized committed history, best first.
    /// A caller scoring the first committed word can supply a leading "<s>".
    pub fn suggest(&self, history: &[&str]) -> &[String] {
        let predictions = &self.data.predictions;
        match history {
            [] => &predictions[""],
            [earlier @ .., last] => {
                let last = self.history_word(last);
                if let Some(previous) = earlier.last() {
                    let previous = self.history_word(previous);
                    if let Some(words) = predictions.get(&format!("{previous} {last}")) {
                        return words;
                    }
                }
                predictions.get(last).unwrap_or_else(|| &predictions[""])
            }
        }
    }

    fn is_history_word(&self, word: &str) -> bool {
        matches!(word, START | UNKNOWN) || self.data.vocabulary.contains(word)
    }

    fn history_word<'a>(&self, word: &'a str) -> &'a str {
        if self.is_history_word(word) {
            word
        } else {
            UNKNOWN
        }
    }
}
