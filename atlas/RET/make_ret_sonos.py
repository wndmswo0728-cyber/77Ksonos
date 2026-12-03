"""SONOS retention decks from the team deck with only the required changes (user, 2026-12-02).

Source: atlas/RET/team_original/SONOS_retention.in (team deck, uploaded). Output: atlas/RET/SONOS/{300,77}/SONOS_RET_{300,77}K.in,
identical except `set temp`. Changes (nothing else):
  1. temperature on every MODELS line: `models srh ^pf.nitride temperature=@temp` after the three stack MATERIAL lines and before
     CONTACT (manual 2.5.2); the old `models srh` before `solve init` removed. The retention line already has temperature=.
  2. no reads and no `solve init` with charge in part 1; the three saved states (initial, PGM, RETEN) are read in a second
     `go atlas` with the three stack materials as insulators, after LOAD (V3 SONOS_READ form), drain to 0.1 V in small steps.
  3. the three reads use the same models: `models srh ^pf.nitride temperature=@temp` (no `mos`, PF off in static solves).
  4. NIT.N 1e17 ... 1e19 in 66 steps (two steps did not converge at 77 K, diag R1); same box as the team lines.
  5. Nnit = 5e19 (team value; the uploaded SONOS deck said 7e19).
File names (user): every output starts with the structure name and ends with the temperature, SONOS_RET_<kind>_..._${temp}K.<ext>
(e.g. ..._cwf_4.05|_77K.str; ${var} substitution: DeckBuild manual p.107), so they do not mix with the MW (P/E) decks.
Precision test decks SONOS_RET_P160_<T>K.in: only simflags="-160" on both GO lines, outputs SONOS_RET_P160_*.
Kept as in the team deck: plain `go atlas` (64-bit), no ni.min, `models mos srh pf.nitride` for the retention transient,
`solve init sonos`, METHOD lte2step dt.max 1e7, tau.n/tau.p, read ranges.
TANOS/TANS (2026-12-03, used by make_ret_pfk.py): the same changes applied to the team decks atlas/original_300K/TANOS_Retention.in and
TANS_Retention.in (= the uploaded team_retention_300K decks); outputs <DEV>_RET_*; the team's short initial save name (TANOS_initial.str)
gets the full name; PGM read from 1 V instead of 2 V (team TANOS 300 K PGM VT(1e-9 A) 2.006 V lies at the team start 2 V; TANS lower).
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRCS = {'SONOS': os.path.join(HERE, 'team_original', 'SONOS_retention.in'),
        'TANOS': os.path.join(HERE, '..', 'original_300K', 'TANOS_Retention.in'),
        'TANS': os.path.join(HERE, '..', 'original_300K', 'TANS_Retention.in')}
TOX = {'SONOS': 'oxide', 'TANOS': 'SiO2', 'TANS': 'SiO2'}          # tunnel-oxide material name in the team decks
PGM_START = {'SONOS': 2, 'TANOS': 1, 'TANS': 1}                     # team 2 V; TANOS/TANS from 1 V (see docstring)
_src = {}


def source(dev):
    if dev not in _src:
        _src[dev] = [l.rstrip('\r\n') for l in open(SRCS[dev], encoding='latin-1')]
    return _src[dev]


def find(pred, start=0, dev='SONOS'):
    src = source(dev)
    for i in range(start, len(src)):
        if pred(src[i]):
            return i
    raise ValueError('line not found')


NIT = ['1e17', '2.5e17', '5e17', '7.5e17', '1e18'] + [f'{v / 100:g}e18' for v in range(125, 376, 25)] \
      + [f'{v / 1000:g}e18' for v in range(3875, 10001, 125)]
NIT = [('1e19' if n == '10e18' else n) for n in NIT]
assert len(NIT) == 66 and NIT[-1] == '1e19' and NIT[15] == '3.75e18' and NIT[16] == '3.875e18', NIT

M_ALL = 'models srh ^pf.nitride temperature=@temp'


def stack(dev):
    return ('material material=$toxide semiconductor', f'material material={TOX[dev]} semiconductor',
            'material material=nitride semiconductor')


def rename(l, dev='SONOS'):
    if l.strip() == f'save outf={dev}_initial.str':          # TANOS/TANS team decks: short initial name -> full name (LOADed in part 2)
        return f'save outf={name("initial", "str", dev)}'
    for a, b in ((f'{dev}_initial_nt_', f'{dev}_RET_initial_nt_'), (f'{dev}_PGM_nt_', f'{dev}_RET_PGM_nt_'),
                 (f'{dev}_RETEN_nt_', f'{dev}_RET_RETEN_nt_'), ('TRNS_Retention_nt_', f'{dev}_RET_TRNS_Retention_nt_')):
        l = l.replace(a, b)
    return l.replace('_cwf_$cwf|.str', '_cwf_$cwf|_${temp}K.str').replace('_cwf_$cwf|.log', '_cwf_$cwf|_${temp}K.log')


def name(kind, ext, dev='SONOS'):
    return f'{dev}_RET_{kind}_nt_$Nnit|_Et_$Enit|_Tbox_$Tbox|_Nsub_$Nsub|_toxide_$toxide|_cwf_$cwf|_${{temp}}K.{ext}'


def header(temp, insulator, dev='SONOS'):
    """team lines from `go atlas` to the PROBE line, with changes 1 and 5 (and insulators for part 2)."""
    src, STACK = source(dev), stack(dev)
    i0 = find(lambda l: l.startswith('go atlas'), dev=dev)
    i1 = find(lambda l: l.startswith('probe name=netcharge'), dev=dev)
    out = []
    for l in src[i0:i1 + 1]:
        if l.startswith('set Nnit='):
            l = 'set Nnit=5e19'
        elif l.startswith('set temp='):
            l = f'set temp={temp}'
        elif l.startswith(STACK):
            if insulator:
                l = l.replace(' semiconductor ', ' insulator ')
            out.append(l)
            if l.startswith('material material=nitride'):
                out += ['', '# change 1: temperature on every MODELS line, MODELS before CONTACT (manual 2.5.2)', M_ALL]
            continue
        out.append(l)
    assert sum(l == M_ALL for l in out) == 1, 'models line not inserted'
    assert sum(l.startswith(('material material=$toxide', f'material material={TOX[dev]} ', 'material material=nitride'))
               for l in out) == 3
    return out


def part1(temp, dev='SONOS'):
    src = source(dev)
    out = header(temp, insulator=False, dev=dev)
    i = find(lambda l: l.startswith('probe name=netcharge'), dev=dev) + 1
    end = find(lambda l: l.startswith('################ Tranfer curve after Retention'), dev=dev)
    body = src[i:end]
    res, skip = [], False
    k = 0
    while k < len(body):
        l = body[k]
        if l.strip() == 'models srh':                          # change 1: replaced by the header MODELS line
            res.append('# change 1: the old "models srh" (no temperature) is replaced by the MODELS line before CONTACT')
            k += 1
            continue
        if l.startswith('solve vcgate=0 vstep=-0.1 name=cgate vfinal=-1'):   # change 2: initial read -> part 2
            j = find(lambda x: x.strip() == 'log off', i + k, dev) - i
            res.append('# change 2: initial read moved to part 2 (LOAD of the saved initial state)')
            k = j + 1
            continue
        if l.startswith('solve nit.'):                          # change 4: 66 NIT.N steps
            j = k
            while body[j].startswith('solve nit.') or body[j].strip() == '':
                if body[j].startswith('solve nit.'):
                    last = body[j]
                j += 1
            box = last.split(' nit.n=')[0]
            res.append('# change 4: NIT.N in 66 steps to 1e19 (two steps did not converge at 77 K, diag R1); NIT.N overwrites')
            res += [f'{box} nit.n={n}' for n in NIT]
            res.append('')
            k = j
            continue
        if l.startswith('solve vcgate=0 vstep=0.1 name=cgate vfinal=2'):     # change 2: PGM read -> part 2
            j = find(lambda x: x.strip() == 'log off', i + k, dev) - i
            res.append('# change 2: PGM read and the following "solve init" moved out (read in part 2)')
            k = j + 1
            continue
        res.append(l)
        k += 1
    out += [rename(l, dev) for l in res]
    return out


def read_block(kind, title, vstart, vend, master, dev='SONOS', note=''):
    log = f'log outf={name(kind, "log", dev)}' + (' master' if master else '')
    gate = 'solve vcgate=0 vstep=%s name=cgate vfinal=%g' % ('0.1' if vstart > 0 else '-0.1', vstart)
    return ['', f'######## {title}: {note or "team range"} {vstart:g} -> {vend:g} V ########', M_ALL,
            f'load infile={name(kind, "str", dev)} master', 'solve prev',
            '# drain to 0.1 V in small steps at Vg = 0 (one 0.1 V step diverges at 77 K)',
            'solve vdrain=0.0001', 'solve vdrain=0.001', 'solve name=drain vstep=0.001 vfinal=0.01',
            'solve name=drain vstep=0.005 vfinal=0.1', '# gate to the start of the team sweep (not logged), then the team sweep',
            gate, log, f'solve vcgate={vstart:g} vstep=0.1 name=cgate vfinal={vend:g}', 'log off']


def part2(temp, dev='SONOS'):
    h = header(temp, insulator=True, dev=dev)
    h[0:1] = ['', '', '######################## part 2: reads (change 2) ########################', 'go atlas',
              '# fresh ATLAS run, gate stack as insulators in the header (manual p.318); the saved states are LOADed']
    h = [l for l in h if not l.startswith('TITLE')]
    h.insert(4, 'TITLE planar device simulation')
    out = h
    out += ['', '# change 3: the same models for all three reads (no mos, PF off in static solves)']
    out += read_block('initial', 'initial read', -1, 3, master=False, dev=dev)
    ps = PGM_START[dev]
    out += read_block('PGM', 'PGM read', ps, 6, master=True, dev=dev,
                      note='' if ps == 2 else 'team range 2 -> 6 V started at 1 V (VT near 2 V), here')
    out += read_block('RETEN', 'read after retention', -1, 3, master=True, dev=dev)
    out += ['', 'quit']
    return out


def deck(temp, dev='SONOS'):
    i0 = find(lambda l: l.startswith('go atlas'), dev=dev)
    pre = source(dev)[:i0]
    return pre + part1(temp, dev) + part2(temp, dev)


def deck_p160(temp, dev='SONOS'):
    """precision test (user, 2026-12-02): the RET deck with only simflags="-160" on both GO lines; outputs <DEV>_RET_P160_*."""
    out = []
    for l in deck(temp, dev):
        if l.strip() == 'go atlas':
            l = 'go atlas simflags="-160"'
        out.append(l.replace(f'{dev}_RET_', f'{dev}_RET_P160_'))
    assert sum(l.startswith('go atlas simflags="-160"') for l in out) == 2
    return out


if __name__ == '__main__':
    for T in (300, 77):
        d = os.path.join(HERE, 'SONOS', str(T))
        os.makedirs(d, exist_ok=True)
        for fn, lines in ((f'SONOS_RET_{T}K.in', deck(T)), (f'SONOS_RET_P160_{T}K.in', deck_p160(T))):
            p = os.path.join(d, fn)
            open(p, 'w').write('\n'.join(lines) + '\n')
            print('wrote', p)
