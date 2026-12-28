#!/usr/bin/env python3
"""One APK with the packs inside, for an install on the headset itself, without a computer.
  tools/one-file.py <SPEED-x.apk> <out.apk>      packs are read from the folder packs/ beside the APK
The app and the packs stay byte for byte what they are: the packs are only added as assets/packs/<file>, stored, and the file is signed
again with the same key (the debug key every build has had, so it installs over any earlier one). ContentPacks.cs reads them where they lie."""
import glob, json, os, shutil, subprocess, sys, zipfile, zlib
apk, out = sys.argv[1:3]; packs = os.path.join(os.path.dirname(os.path.abspath(apk)), 'packs'); rows = json.load(open(os.path.join(packs, 'packs.json')))['packs']
tools = sorted(glob.glob('/home/you/Unity/Hub/Editor/6000.6.8f1/Editor/Data/PlaybackEngines/AndroidPlayer/SDK/build-tools/*'))[-1]; key = os.path.expanduser('~/.android/debug.keystore'); raw = out + '.raw'
assert not os.path.exists(out), out + ' is there already'
own = json.load(open(apk[:-4] + '.packs.json')); assert own['packs'] == rows, 'the packs beside this APK are from another build'
shutil.copyfile(apk, raw)
with zipfile.ZipFile(raw, 'a', zipfile.ZIP_STORED) as z:
    before = {i.filename: (i.CRC, i.file_size) for i in z.infolist()}
    for r in rows:
        i = zipfile.ZipInfo('assets/packs/' + r['file'], (2026, 1, 1, 0, 0, 0)); i.compress_type = zipfile.ZIP_STORED; i.external_attr = 0o644 << 16; i.file_size = r['bytes']
        with open(os.path.join(packs, r['file']), 'rb') as f, z.open(i, 'w') as t: shutil.copyfileobj(f, t, 1 << 22)
subprocess.run([tools + '/zipalign', '-f', '-p', '4', raw, out], check=True); os.remove(raw)
subprocess.run([tools + '/apksigner', 'sign', '--ks', key, '--ks-pass', 'pass:android', '--v1-signing-enabled', 'false', '--v2-signing-enabled', 'true', '--v3-signing-enabled', 'false', '--v4-signing-enabled', 'false', out], check=True)
subprocess.run([tools + '/zipalign', '-c', '-p', '4', out], check=True)
certs = [subprocess.run([tools + '/apksigner', 'verify', '--print-certs', p], check=True, capture_output=True, text=True).stdout.split('SHA-256 digest: ')[1].split()[0] for p in (apk, out)]; assert certs[0] == certs[1], 'signed with another key'
with zipfile.ZipFile(out) as z:
    after = {i.filename: (i.CRC, i.file_size) for i in z.infolist() if not i.filename.startswith('assets/packs/')}; assert after == before, 'the app itself changed'
    for r in rows:
        i = z.getinfo('assets/packs/' + r['file']); crc = 0
        with open(os.path.join(packs, r['file']), 'rb') as f:
            while b := f.read(1 << 22): crc = zlib.crc32(b, crc)
        assert i.compress_type == 0 and i.file_size == r['bytes'] and i.CRC == crc, r['file']
size = os.path.getsize(out); assert size < 2 ** 31 - 1, 'over 2 GiB: some installers stop there'
print('PASS', os.path.basename(out), size, 'bytes,', len(before), 'files of the app unchanged,', len(rows), 'packs inside, same key', certs[0][:12])
