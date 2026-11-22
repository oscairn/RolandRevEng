"""Corpus coverage of the shape-gated interpreter, next to the profile-gated emulator.

Counts every packet of the 61,334 in the three images (survey.corpus()) as:
  exact / assumed / context : its shape and extension operands match a table entry of that class
  shape-other-operands      : known shape, but extension operands never checked (refused)
  unknown                   : any other packet (refused)
and the distinct control words by the best class of a shape they occur in.

  python -I coverage_interp.py      # prints JSON, writes out/coverage_interp.json
"""
import collections
import json

import bmc_interp as interp
import bmc_survey as survey
from bmc_dsp import command_count, packets


def main():
    programs = survey.corpus()
    counts, words = collections.Counter(), collections.defaultdict(set)
    corpus_words = collections.Counter()
    for p in programs:
        for _, w in packets(p['stream']):
            if w[0] < 32:
                counts['unknown'] += 1
                continue
            controls = w[1:1 + command_count(w[0])]
            corpus_words.update(controls)
            entry = interp.SHAPE_TABLE.get(interp.control_shape(w))
            if entry is None:
                counts['unknown'] += 1
            elif interp.fixed_words(w) not in entry['variants']:
                counts['shape-other-operands'] += 1
            else:
                counts[entry['class']] += 1
    rank = {'exact': 0, 'assumed': 1, 'context': 2}
    best = {}
    for shape, entry in interp.SHAPE_TABLE.items():
        for word in shape[1:]:
            if word not in best or rank[entry['class']] < rank[best[word]]:
                best[word] = entry['class']
    by_class = collections.Counter(best.values())
    result = dict(
        packets=sum(counts.values()), packets_by_class=dict(counts),
        distinct_control_words_in_table=len(best), distinct_control_words_by_class=dict(by_class),
        distinct_control_words_in_corpus=len(corpus_words),
        corpus_control_word_uses_in_exact_words=sum(n for w, n in corpus_words.items() if best.get(w) == 'exact'),
        corpus_control_word_uses=sum(corpus_words.values()))
    (survey.HERE / 'out' / 'coverage_interp.json').write_text(json.dumps(result, indent=1) + '\n')
    print(json.dumps(result, indent=1))


if __name__ == '__main__':
    main()
