#!/usr/bin/env python3
"""Release check for Warp Speed VR 0.5.6, no Unity needed (a few seconds).
Counts what the spec promises, resolves every unlock, sound and voice line to a file, scans the words on screen, and with an
APK checks the package itself: size, id, version, permissions, and that it holds the same maps, tracks and sounds as the project.
Content packs are looked for in the folder "packs" beside the APK; without it the APK must hold everything.
  tools/release-check.py [SPEED-0.5.6-bN.apk]"""
import glob, hashlib, json, os, re, subprocess, sys, zipfile
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = R + '/Assets/Ashfall/Integration/Playable'; S = R + '/Assets/StreamingAssets/PlayableR23'
bad = []; good = 0
def check(ok, what, detail=''):
    global good
    if ok: good += 1
    else: bad.append(what)
    print(('ok    ' if ok else 'FAIL  ') + what + (('  ' + str(detail)) if detail != '' else ''))
def src(path): return open(path, encoding='utf-8-sig', errors='replace').read()
files = {f: src(f) for f in glob.glob(P + '/**/*.cs', recursive=True)}
every = '\n'.join(files.values())

# ---- the promised content
cat = json.load(open(P + '/Progression/Resources/WarpSpeedProgression.json')); ids = [u['id'] for u in cat['start'] + cat['unlocks']]
index = json.load(open(S + '/Maps/forge-index.json')); maps = sorted(os.path.basename(d.rstrip('/'))[6:] for d in glob.glob(S + '/Maps/forge-*/'))
check(len(maps) >= 17, 'at least 17 maps installed', len(maps))
locked = sorted(i[4:] for i in ids if i.startswith('map:')); check(locked == maps, 'every installed map is in the unlock catalog and the other way round', sorted(set(maps) ^ set(locked)))
courses = src(P + '/Speed/Skyjack/SkyjackCourses.cs') if os.path.exists(P + '/Speed/Skyjack/SkyjackCourses.cs') else next(t for t in files.values() if 'class SkyjackCourses' in t)
tracks = sorted(os.path.basename(d.rstrip('/')) for d in glob.glob(S + '/Tracks/*/')); named = [t for t in tracks if '"' + t + '"' in courses]
check(len(named) == len(tracks) and len(tracks) >= 7, 'every built track is a course', '%d tracks beside SOUNDHOLE and its remix' % len(tracks))
for t in tracks:
    need = [n for n in ('map.json', 'track.json', 'geometry.bytes') if not os.path.exists(S + '/Tracks/' + t + '/' + n)]; check(not need, 'track ' + t + ' is complete', need or '')
import zlib
unsorted_ = [] # tools/map-order.py: what lies on top of what, so posters and lit windows are drawn over the wall they hang on (0.5.2)
for d in sorted(glob.glob(S + '/Maps/forge-*/') + glob.glob(S + '/Tracks/*/')):
    m = json.load(open(d + 'map.json', encoding='utf-8')); fits = m.get('chunkOrderOf') == zlib.crc32(open(d + 'geometry.bytes', 'rb').read()) and len(m.get('chunkOrder', [])) == m['chunks']
    if not fits: unsorted_.append(os.path.basename(d.rstrip('/')))
check(not unsorted_, 'every arena and track knows what lies on top of what (tools/map-order.py)', unsorted_ or '')
gigs = re.findall(r'Gig\("([a-z_]+)", "([^"]+)", (\d), "([a-z-]+)"', src(P + '/Speed/Gigs/SpeedGigs.cs')); check(len(gigs) == 12, '12 gigs', len(gigs)); check(all(g[3] in maps for g in gigs), 'every gig has its map', [g for g in gigs if g[3] not in maps])
riffs = re.findall(r'new Riff\("([a-z_]+)"', src(P + '/Speed/AllNighter/RiffDeck.cs')); check(len(riffs) == 24, '24 riffs', len(riffs))
for i in ids:
    if i.startswith('riff:'): check(i[5:] in riffs, 'riff in the catalog exists: ' + i[5:]) if i[5:] not in riffs else None
check(sum(i.startswith('glider:') for i in ids) == 6, '6 gliders'); check(len(cat['patches']) == 24, '24 patches', len(cat['patches']))
bosses = [b for b in ('Riot', 'Splitlip', 'Vandal', 'Headliner') if os.path.exists(P + '/Speed/Boss/Boss' + b + '.cs')]; check(len(bosses) == 4, '4 bosses', bosses)
check(len(ids) == len(set(ids)), 'no unlock twice'); top = max(u.get('level', 0) for u in cat['unlocks']); check(top <= 30, 'last unlock at level', top)
band = re.findall(r'"([a-z]+)"', re.search(r'BandIds = \{(.*?)\}', every)[1]); lost = [b + e for b in band for e in ('.bytes', '.png') if not os.path.exists(P + '/Speed/Skyjack/Resources/SkyjackBand/' + b + e)]; check(len(band) == 8 and not lost, '8 race rivals, each with a model and a print', lost or '')
late = [u['id'] for u in cat['unlocks'] if u['id'].split(':')[0] in ('map', 'track', 'record', 'mode', 'circuit') and u['level'] > 25]; check(not late, 'every map, track and mode by level 25', late or '')
early = {}
for u in cat['unlocks']: early[u['level']] = early.get(u['level'], 0) + 1
print('      unlocks per level: ' + ' '.join('%d:%d' % (k, early[k]) for k in sorted(early))); gap = [l for l in range(2, 31) if l not in early]; check(not gap, 'something opens at every level from 2 to 30', gap or '')

# ---- 0.3.1: every gun has its MIDNIGHT MONSTER, with its files and its photo
W = S + '/WeaponSkins/'; guns = json.load(open(W + 'index.json'))['profiles']; have = {g['id']: [s['id'] for s in g['skins'] if s.get('set') == 'monsters'] for g in guns}
check(len(have) == 32 and all(len(v) == 1 for v in have.values()), '32 guns with one monster skin each', [g for g, v in have.items() if len(v) != 1] or '')
gone = [g + '-' + m for g, v in have.items() for m in v for e in ('.r26t', '-proxy.r26t', '.skinbin') if not os.path.exists(W + g + '-' + m + e)]
gone += [g + ' photo' for g, v in have.items() for m in v if m not in src(P + '/UI/Resources/R243SkinPreviews/' + g + '.bytes').split()]; check(not gone, 'their files and menu photos are there', gone or '')

# ---- 0.3.2: nothing downloaded or from another game comes back (campaign/speed/v032/ip)
H = S + '/HandsWeapons/'; art = subprocess.run(['/home/you/miniconda3/envs/gunskins/bin/python', R + '/tools/speed-weapons/own_base_art.py', '--check'], capture_output=True, text=True); check(art.returncode == 0, 'every base gun model is our own geometry', (art.stdout + art.stderr).strip()[-200:])
held = [os.path.basename(f) for f in glob.glob(H + '*') + glob.glob(P + '/HandsWeapons/Resources/**/*', recursive=True) if not f.endswith('.meta')]
check(not [f for f in held if re.match(r'(mg338|wand)\b', f)], 'the two guns from another game are gone', [f for f in held if re.match(r'(mg338|wand)\b', f)] or '')
lic = [os.path.relpath(f, R) for f in glob.glob(S + '/**/*', recursive=True) + glob.glob(P + '/**/Resources/**/*.json', recursive=True) if f.endswith(('.json', '.txt', '.md', '.LICENSE')) and re.search(r'CC[- ]BY[- ]NC|NonCommercial|Fishbones|Jinx', src(f), re.I)]; check(not lic, 'no non-commercial licence in the content', lic[:5] or '')
gate = src(P + '/HandsWeapons/R27WeaponArtGate.cs'); check('Retired={"mg338","wand"}' in gate, 'and they stay retired')

# ---- 0.5.2: the simpler versions of guns, blades, grenades and boxes (tools/gun-detail.py) were made from the models that ship
import struct, zlib
for d in ('WeaponSkins', 'HandsWeapons', 'Explosives', 'Consumables', 'Consumables/Supplies'):
    b = open(S + '/' + d + '/detail.bin', 'rb').read(); n = struct.unpack_from('<iii', b, 0); q = 12; stale = []
    for _ in range(n[2]):
        name = b[q + 1:q + 1 + b[q]].decode(); q += 1 + b[q]; f = S + '/' + d + '/' + name
        if not os.path.exists(f) or zlib.crc32(open(f, 'rb').read()) != struct.unpack_from('<I', b, q)[0]: stale.append(name)
        q += 4
    check(n[:2] == (0x44323552, 1) and not stale, 'simpler versions in %s fit %d model files' % (d, n[2]), stale[:5] or '')

# ---- THE PIT (0.4.0, floor 5 since 0.5.0): floors, enemies, props, music, voices
pit = S + '/Pit'; stage = src(P + '/Speed/Pit/PitStage.cs'); floors = re.findall(r'"([a-z-]+)"', re.search(r'string\[\] All = \{([^}]*)\}', stage).group(1))
check(len(floors) == 10, 'THE PIT has its ten floors', floors)
casts = {}
for f, t in files.items():
    if '/Speed/Pit/Floors/' in f:
        m = re.search(r'Slug[^"]*"([a-z-]+)"', t); c = re.search(r'string\[\] Cast[^{]*\{[^{]*\{([^}]*)\}', t)
        own = re.findall(r'table\["([a-z-]+)"\]', t)
        if own and not set(own) & set(floors + ['after-party']): continue   # a floor of a later version: its code may be here, its foes are not
        if c: casts[os.path.basename(f)[:-3]] = re.findall(r'"([a-z_]+)"', c.group(1))
kinds = sorted({k for c in casts.values() for k in c}); lost = [k for k in kinds if not os.path.exists(pit + '/Foes/' + k + '/foe.json')]
check(len(kinds) >= 50 and not lost, 'every enemy a floor asks for is installed', lost or '%d kinds on %d floors' % (len(kinds), len(casts)))
for f in floors: gone = [n for n in ('map.json', 'pit.json', 'geometry.bytes', 'probes.bytes') if not os.path.exists(pit + '/Floors/' + f + '/' + n)]; check(not gone and os.path.isdir(pit + '/Music/' + f), 'floor ' + f + ' has its rooms and its music', gone or '')

# ---- sounds and voices: every name in the code has a file
have = {os.path.basename(f)[:-4] for f in glob.glob(S + '/SpeedAudio/*.wav')}; player = src(P + '/Speed/SpeedAudioPlayer.cs')
takes = {k: int(n) for k, n in re.findall(r'\{ "([a-z0-9_]+)", (\d+) \}', player)}; pools = {k: re.findall(r'"([a-z0-9_]+)"', v) for k, v in re.findall(r'\{ "([a-z0-9_]+)", new\[\] \{([^}]*)\} \}', player)}
back = dict(re.findall(r'\{ "([a-z0-9_]+)", "([a-z0-9_]+)" \}', player))
def heard(n): return n in have or n in takes and all('%s_%d' % (n, i + 1) in have for i in range(takes[n])) or n in pools and all(x in have for x in pools[n]) or n in back and heard(back[n])
spoken_code = '\n'.join(t for f, t in files.items() if '/Speed/Pit/' not in f)   # THE PIT has its own sounds (checked below); its brains' Loop("nod") is a movement
asked = set(re.findall(r'(?:RaiseSfx|PlayUi|StartLoop|RaiseLoop|Loop|Preload)\("([a-z0-9_]+)"', spoken_code)); silent = sorted(n for n in asked if not heard(n) and '"' + n + '"' in every)
voice = json.load(open(S + '/Voice030/lines.json'))['lines']; spoken = {r['id'] for r in voice}; pool = spoken | {re.sub(r'_\d+$', '', i) for i in spoken}
silent = [n for n in silent if n not in pool and not (n.endswith('_') and any(h.startswith(n) for h in have))]; check(not silent, '%d sounds named in the code have a file' % len(asked), silent or '')
lost = sorted(k for k, n in takes.items() if not all('%s_%d' % (k, i + 1) in have for i in range(n))); check(not lost, '%d sounds with takes have all of them' % len(takes), lost or '')
mute = [r['id'] for r in voice if not os.path.exists(S + '/Voice030/' + r['id'] + '.ogg')]; check(not mute, '%d voice lines have a recording' % len(voice), mute or '')
says = set(re.findall(r'SpeedVoice\.(?:Say|Preload)\(\s*"([a-z0-9_]+)"', every)); gone = sorted(s for s in says if s not in pool and not s.endswith('_')); check(not gone, '%d lines asked for in the code exist' % len(says), gone or '')

# ---- words on screen: strings with a space or in capitals; no dashes, no leftovers
dash = []; old = []
for f, t in files.items():
    if '/Diagnostics/' in f or '/Editor/' in f: continue
    for n, line in enumerate(t.splitlines(), 1):
        code = re.sub(r'^\s*//.*', '', line)
        if 'Debug.Log' in code or 'throw ' in code or 'Exception(' in code: continue
        for s in re.findall(r'"((?:[^"\\]|\\.)*)"', code):
            if re.search('[\u2013\u2014]', s): dash.append('%s:%d %s' % (os.path.relpath(f, P), n, s[:50]))
            if re.search(r'COMING IN A LATER|TODO|LOREM|PLACEHOLDER|HYMN|TALLOWGATE', s): old.append('%s:%d %s' % (os.path.relpath(f, P), n, s[:60]))
words = json.dumps(cat, ensure_ascii=False) + json.dumps(voice, ensure_ascii=False); check(not re.search('[\u2013\u2014]', words), 'no long dashes in the catalog and the voice lines')
check(not dash, 'no long dashes on screen', dash[:6] or ''); check(not old, 'no leftovers on screen', old[:8] or '')

# ---- seals
broken = []
for m in maps:
    d = S + '/Maps/forge-' + m + '/'; j = json.load(open(d + 'map.json')); text = json.dumps(j)
    for n in ('geometry.bytes', 'environment.json', 'gameplay.json'):
        if hashlib.sha256(open(d + n, 'rb').read()).hexdigest() not in text: broken.append(m + '/' + n)
check(not broken, 'map seals', broken or '')

# ---- the package
if len(sys.argv) > 1:
    apk = sys.argv[1]; size = os.path.getsize(apk) / 1e9; z = zipfile.ZipFile(apk); names = {i.filename: i for i in z.infolist()}
    packs = os.path.join(os.path.dirname(os.path.abspath(apk)), 'packs'); listed = json.load(open(packs + '/packs.json'))['packs'] if os.path.exists(packs + '/packs.json') else []
    if listed:
        check(size < 1.0, 'APK under 1 GB, the store limit', '%.3f GB' % size); inside = [n for n in names if any(n.startswith('assets/PlayableR23/' + f + '/') for p in listed for f in p['folders'])]; check(not inside, 'and without what the packs hold', inside[:4] or '')
        wrong = []
        for p in listed:
            f = packs + '/' + p['file']; k = zipfile.ZipFile(f); wrong += [p['name']] if os.path.getsize(f) != p['bytes'] or k.comment.decode() != p['id'] or len(k.infolist()) != p['files'] or k.testzip() is not None else []
            names.update({'assets/PlayableR23/' + i.filename: i for i in k.infolist()})
        check(not wrong, '%d content packs, whole and the ones this list names' % len(listed), wrong or ', '.join('%s %.0f MB' % (p['name'], p['bytes'] / 1e6) for p in listed)); check(max(p['bytes'] for p in listed) < 2e9, 'each under 2 GB')
        short = apk[:-4] + '.packs.json'; check(os.path.exists(short) and json.load(open(short))['packs'] == listed, 'the APK was built with this pack list')
    else: check(size < 2.147, 'one-file APK under 2.147 GB, where 32-bit offsets end', '%.3f GB' % size)
    log = apk[:-4] + '.build.log'; shaders = sorted({l.split("'")[1] for l in open(log, errors='replace') if l.startswith('Shader error')}) if os.path.exists(log) else ['no build log']
    check(not shaders, 'no shader errors in the build', ', '.join(shaders))
    here = {}
    for root, _, fs in os.walk(R + '/Assets/StreamingAssets'):
        for n in fs:
            if not n.endswith('.meta') and not n.startswith('.'): here['assets/' + os.path.relpath(os.path.join(root, n), R + '/Assets/StreamingAssets')] = os.path.getsize(os.path.join(root, n))
    # Painted guns: the Quest reads the compressed file, the PNGs beside it stay on the PC (Editor/Playable/V030LeaveOutDesktopPaint.cs).
    W = 'assets/PlayableR23/WeaponSkins/'; paint = [k for p in json.load(open(S + '/WeaponSkins/index.json'))['profiles'] for k in p.get('skins') or [] if k.get('albedo') and k.get('surface')]
    check(len(paint) > 50 and all(W + k[f] in names for k in paint for f in ('astc', 'proxy')), '%d painted guns have their compressed paint' % len(paint)); pc = {W + k[f] for k in paint for f in ('albedo', 'surface')}
    check(not [n for n in pc if n in names], 'and leave the PC pictures out'); here = {n: v for n, v in here.items() if n not in pc}
    # 0.5.2: pictures go in as the headset's graphics chip reads them, under the same names (tools/pack-pictures.py): made from this very picture, and all of them.
    import importlib.util
    spec = importlib.util.spec_from_file_location('pack_pictures', R + '/tools/pack-pictures.py'); pp = importlib.util.module_from_spec(spec); spec.loader.exec_module(pp); pre = 'assets/PlayableR23/'
    pics = [n for n in here if n in names and (pp.wanted(n[len(pre):]) or n[len(pre):].split('/')[0] in pp.APP and n.endswith('.png'))]; books = [z] + [zipfile.ZipFile(packs + '/' + p['file']) for p in listed]; held = {}
    for k in books:
        for i in k.infolist(): held[(i.filename if k is z else pre + i.filename)] = k
    odd = []
    for n in pics:
        k = held[n]; head = k.open(n if k is z else n[len(pre):]).read(48)
        if head[:4] != b'R26T' or struct.unpack_from('<I', head, 36)[0] != zlib.crc32(open(R + '/Assets/StreamingAssets/' + n[7:], 'rb').read()): odd.append(n)
    check(len(pics) > 500 and not odd, '%d pictures are the headset versions of the ones here' % len(pics), odd[:4] or ''); pics = set(pics)
    miss = [n for n in here if n not in names]; size_ = [n for n in here if n in names and n not in pics and names[n].file_size != here[n]]; more = [n for n in names if n.startswith('assets/PlayableR23/') and n not in here]
    check(not miss, '%d data files are in the APK' % len(here), miss[:5] or ''); check(not size_, 'with the same sizes', size_[:5] or ''); check(not more, 'and no old ones', more[:5] or '')
    loose = [n for n in here if n in names and n.endswith(('.r26t', '.skinbin', '.bytes', '.meshbin')) and names[n].compress_type == 0 and names[n].file_size > 4096]; check(not loose, 'maps, skins and models are packed (lossless, saves about 0.6 GB)', '%d are not, build-quest.sh passes -ashfallCompressGeometry true' % len(loose) if loose else '')
    odd = [n for n in here if n in names and n.endswith(('map.json', 'gameplay.json', 'geometry.bytes', 'track.json')) and (zlib.crc32(open(R + '/Assets/StreamingAssets/' + n[7:], 'rb').read()) & 0xffffffff) != names[n].CRC]; check(not odd, 'maps and tracks byte for byte', odd[:5] or '')
    tools = sorted(glob.glob('/home/you/Unity/Hub/Editor/6000.6.8f1/Editor/Data/PlaybackEngines/AndroidPlayer/SDK/build-tools/*/aapt*'))
    if tools:
        b = subprocess.run([tools[0], 'dump', 'badging', apk], capture_output=True, text=True).stdout; m = re.search(r"package: name='([^']+)' versionCode='(\d+)' versionName='([^']+)'", b); store = m is not None and m.group(1) == 'com.ingoldrecords.warpspeedvr'; check(m is not None and m.group(1) in ('org.example.warpspeed.v030', 'com.ingoldrecords.warpspeedvr') and m.group(3).startswith("0.5.6"), 'package' + (' of the store' if store else ''), m.groups() if m else b[:200])
        print('      permissions: ' + ', '.join(sorted(re.findall(r"uses-permission: name='(?:android\.permission\.|[a-z.]*)?([A-Za-z_.]+)'", b)))); 
        # 0.5.5: the Meta store's manifest rules (developers.meta.com/vr/resources/publish-mobile-manifest, permissions-prohibited)
        may = {'INTERNET', 'ACCESS_NETWORK_STATE', 'RECORD_AUDIO', 'MODIFY_AUDIO_SETTINGS', 'BLUETOOTH', 'OPENXR', 'OPENXR_SYSTEM', 'DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION'}
        more = sorted({p.rsplit('.', 1)[1] for p in re.findall(r"uses-permission: name='([^']+)'", b)} - may); check(not more, 'no permission beyond the eight known ones, none of them prohibited by the store', more or '')
        labels = sorted(set(re.findall(r"application-label[^:]*:'([^']*)'", b))); check(labels == ['Warp Speed VR'], 'the name under the icon', labels)
        x = subprocess.run([tools[0], 'dump', 'xmltree', apk, 'AndroidManifest.xml'], capture_output=True, text=True).stdout
        def manifest(what, pattern): check(re.search(pattern, x, re.S) is not None, 'manifest: ' + what)
        manifest('head tracking required', r'headtracking.{0,200}?required[^\n]*0xffffffff'); manifest('starts in VR', r'com\.oculus\.intent\.category\.VR'); manifest('not among the recent apps', r'excludeFromRecents[^\n]*0xffffffff'); manifest('knows when a system menu is open', r'focusaware.{0,200}?0xffffffff')
        check('debuggable' not in x or re.search(r'debuggable[^\n]*\)0x0\b', x) is not None, 'manifest: not a debug build'); check("install-location:'auto'" in b, 'manifest: may live on any storage'); check("targetSdkVersion:'34'" in b and re.search(r"(sdkVersion|minSdkVersion):'32'", b) is not None, 'manifest: Android 32 to 34')
        if store: manifest('Quest 2, 3 and 3S', r'supportedDevices.{0,200}?"quest2\|quest3\|quest3s"')
print('%s  %d ok, %d failed' % ('PASS' if not bad else 'FAIL', good, len(bad))); sys.exit(1 if bad else 0)
