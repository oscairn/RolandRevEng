"""Two-channel producer provenance around ded4/maximum; 5d52 stays two-candidate.

Follow-up to the paired negative-bias study
(`negative_short_add_study.py`).  GASSPH, GASSDLY and GAMPSIM each contain exactly
two native `+(-.25)` FADD chains and two DSP `a400`(=-.25) literals.  This pass
establishes the two *channel* chains independently, proves that `5d52` is one of
the two native adds (not a third), and records that the two candidate addresses
remain unseparated in the absence of a DSP source/port discriminant.  No new DSP
execution profile is admitted (subset stays 19).
"""
import hashlib

from bmc_dsp import command_count, literal, packets
from line_shaping_study import NATIVE_SHA256, _finite
from negative_short_add_study import CONTEXTS, checked_chain, packet_context, reference

# Packets are identified by their 5d52 packet byte offset (same as CONTEXTS).
# Each row: class, 5d52 packet offset, earlier/previous literal packet offset,
# short pool field offset (a400 = -.25), earlier a400 pool word index,
# family of the 5d52 packet, and the unresolved 5a/b1-family previous/following headers.
NEIGHBORHOOD = (
    ('SIM_MFX_GASSPH', 0x25c, 0x236, 0x25c + 10, (0x5a08, 0xb10b, 0x4b09)),
    ('SIM_MFX_GASSDLY', 0x240, 0x21c, 0x240 + 10, (0x5a09, 0x6209, 0x6207)),
    ('SIM_MFX_GAMPSIM', 0x2a4, 0x27e, 0x2a4 + 10, (0xb108, 0xbe0b, 0x5c07)),
)


def whole_callback_negative_adds(native, zero_rooms=3, b25_register=None):
    """Scan the entire recovered callback for `fmov #-0.25` definitions and the
    FADD instructions that consume that exact register.  The negative study's
    `checked_chain` already validates the two dependency chains against the
    independent scalar reference; this scan proves there is no third `-.25` add,
    i.e. the short `5d52` add must be one of the two surviving candidates.
    """
    import lib
    decoder = lib.md()
    decoder.detail = True
    addresses = sorted(native)
    lo, hi = addresses[0], addresses[-1] + 4
    definitions, consumers = [], []
    for ins in decoder.disasm(lib.Z[lo:hi], lo):
        if ins.mnemonic == 'fmov' and '#-0.25' in ins.op_str:
            definitions.append((ins.address, ins.op_str.split(',')[0]))
        elif ins.mnemonic == 'fadd':
            op = ins.op_str
            dst = op.split(',')[0]
            srcs = [part.strip() for part in op.split(',')[1:]]
            for definition, reg in definitions:
                if any(src == reg for src in srcs):
                    consumers.append((ins.address, op, reg))
    return definitions, consumers


def two_channel_evidence(native, bounds, chains):
    """Bind each chain's source register and add address; confirm the two chains
    are distinct register families sharing one `-.25` definition."""
    result = []
    constant_defs = set()
    for source, groups in chains:
        _, magnitude, bias, floor, gain = groups
        constant, additive = bias
        ci = native[constant]
        if ci.mnemonic != 'fmov' or '#-0.25' not in ci.op_str:
            raise ValueError('Native -.25 definition differs')
        constant_defs.add(constant)
        dst = native[additive].op_str.split(',')[0]
        result.append(dict(
            clipped_source=source,
            magnitude_add_address=additive,
            biased_destination=dst,
            constant_definition=constant,
        ))
    return dict(chains=result,
                shared_constant_definition=len(constant_defs) == 1,
                single_constant=True,
                distinct_sources=len({r['clipped_source'] for r in result}) == len(result))


def report():
    import lib
    from header_study import families, UnsupportedLayout
    from limit_control_study import native_context
    if hashlib.sha256(lib.Z).hexdigest() != NATIVE_SHA256:
        raise ValueError('Expected pinned native image')
    results = []
    for cls, short_packet, earlier_packet, short_lit_field, headers in NEIGHBORHOOD:
        program, native, _, _, _ = native_context(cls)
        rows = packets(program)
        index = next(i for i, row in enumerate(rows) if row[0] == short_packet)
        previous = rows[index - 1][1]
        words = rows[index][1]
        following = rows[index + 1][1]
        if packet_context(previous, words, following) != cls:
            raise ValueError('Native class differs from the 5d52 neighborhood')
        if families(words[0]) != (1, 1, 4) or literal(program[short_lit_field:short_lit_field + 2]) != -.25:
            raise ValueError('Selected short 5d52 literal/family differs')

        # The earlier 5a/b1-family literal packet also carries a400 = -.25.
        earlier = dict(rows)[earlier_packet]
        earlier_control_len = 1 + command_count(earlier[0])
        earlier_a400 = None
        for position, word in enumerate(earlier):
            if word == 0xa400 and position >= earlier_control_len:
                earlier_a400 = position - earlier_control_len
                break
        if earlier_a400 is None:
            raise ValueError('Earlier 5a/b1-family packet lacks its a400 pool literal')

        # Confirm the `ded4`/`9450` producer packet (previous) and the
        # `d550`/`d554` standalone tail (following) survive around the short add.
        producers = dict(
            ded4_in_previous=0xded4 in previous,
            max9450_in_previous=0x9450 in previous,
            max_in_following=sorted(set(w for w in (0xd550, 0xd554) if w in following)),
            ded4_packet_ctrl=list(previous[1:1 + command_count(previous[0])]),
        )

        # Whole-callback bound: exactly two -0.25 adds, one constant definition.
        definitions, consumers = whole_callback_negative_adds(native)
        if len(definitions) != 1 or len(consumers) != 2:
            raise ValueError(f'{cls}: expected one -.25 definition and two FADD consumers')
        if not all(any(c[2] == definitions[0][1] for c in consumers if c[0] == add)
                   for add in (consumers[0][0], consumers[1][0])):
            raise ValueError(f'{cls}: both adds must reuse the single -.25 definition')

        # Two channel chains, independently checked against the scalar reference.
        _, _, _, _, _, bounds, chains = next(row for row in CONTEXTS if row[0] == cls)
        outputs = [checked_chain(native, bounds, *chain) for chain in chains]
        chain_evidence = two_channel_evidence(native, bounds, chains)

        # Headers around 5d52 are the unresolved 5a/b1 (and neighbour) families.
        def header_state(header):
            try:
                return families(header)
            except UnsupportedLayout:
                return 'unresolved'
        results.append(dict(
            cls=cls, short_packet=short_packet, short_literal_field=short_lit_field,
            short_family=families(words[0]),
            short_add_candidates=[chain_evidence['chains'][i]['magnitude_add_address'] for i in (0, 1)],
            chain_source_registers=[chain_evidence['chains'][i]['clipped_source'] for i in (0, 1)],
            earlier_literal_packet=earlier_packet,
            earlier_a400_position=earlier_a400,
            producer_neighborhood=producers,
            packet_headers=[header_state(h) for h in headers],
            whole_callback_negative_definitions=len(definitions),
            whole_callback_negative_adds=len(consumers),
            distinct_sources=chain_evidence['distinct_sources'],
            single_shared_constant=chain_evidence['single_constant'],
            unique_short_add_binding_verified=False,
            isolated_opcode_admission=False,
        ))
    return dict(native_sha256=NATIVE_SHA256, contexts=results, short_add_ambiguous=True,
                channel_chains_preserved=True, unique_add_candidates=2,
                exact_profile_count=19, profile_count_added=0,
                bmc_execution_verified=False, native_execution_verified=False,
                ded4_semantics='unresolved', maximum_semantics='unresolved',
                lin_pair_unchanged=True)


if __name__ == '__main__':
    import argparse
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out')
    args = parser.parse_args()
    result = report()
    print(json.dumps(result, indent=2, allow_nan=False))
    if args.out:
        from pathlib import Path
        Path(args.out).expanduser().write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
