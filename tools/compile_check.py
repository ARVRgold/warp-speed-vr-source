#!/usr/bin/env python3
"""Compile Unity C# without launching/licensing Unity. Outputs stay in the chosen output directory and package cache.

Uses the installed editor's exact built-ins and lockfile-pinned registry packages.
Checks Android player and Linux Editor with Android selected. This is a Roslyn
source/API check, not asset import, IL postprocessing, shader or native validation.
"""
import argparse
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import struct
import time
from datetime import datetime

HOME = Path.home()
BASE = Path(__file__).resolve().parents[1]

def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def version(v):
    return tuple(int(x) for x in re.findall(r'\d+', v)[:3])

def satisfies(v, expr):
    # Unity version expressions: a bare version is a minimum, [a,b) a range.
    if not expr:
        return True
    if expr[0] in '[(':
        bounds = expr[1:-1].split(',')
        if len(bounds) == 1:
            return version(v) == version(bounds[0])
        lo, hi = bounds
        return ((not lo or (version(v) >= version(lo) if expr[0] == '[' else version(v) > version(lo)))
                and (not hi or (version(v) <= version(hi) if expr[-1] == ']' else version(v) < version(hi))))
    return version(v) >= version(expr)

def fetch_package(item, builtin, cache):
    name, entry = item
    v = entry['version']
    b = builtin / name
    if (b / 'package.json').exists() and read_json(b / 'package.json')['version'] == v:
        return name, b
    if name.startswith('com.unity.modules.'):
        raise RuntimeError(f'Installed editor lacks built-in {name}@{v}')
    dest = cache / 'packages' / f'{name}@{v}'
    if (dest / 'package.json').exists():
        return name, dest
    # This seed is designed for local builds. Use Unity's already resolved package
    # if the separately maintained compile-check cache has no matching version.
    project = Path.cwd()
    for package in sorted((project / 'Library/PackageCache').glob(name + '@*')):
        manifest = package / 'package.json'
        if manifest.exists() and read_json(manifest)['version'] == v:
            return name, package
    raise RuntimeError(f'Local package missing: {name}@{v}. Import the project in Unity first.')


def constraints(items, defines):
    return all(any((term.strip()[1:] not in defines if term.strip().startswith('!')
                    else term.strip() in defines) for term in line.split('||')) for line in items)

def managed_dll(path):
    data = path.read_bytes()
    if data[:2] != b'MZ' or len(data) < 64:
        return False
    pe = struct.unpack_from('<I', data, 60)[0]
    if data[pe:pe+4] != b'PE\0\0':
        return False
    optional = pe + 24
    magic = struct.unpack_from('<H', data, optional)[0]
    directories = optional + (112 if magic == 0x20b else 96)
    return len(data) >= directories + 120 and struct.unpack_from('<I', data, directories + 14*8)[0] != 0

def source_files(root):
    return sorted(p for p in root.rglob('*.cs')
                  if not any(x.endswith('~') or x.startswith('.') for x in p.relative_to(root).parts))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', nargs='?', type=Path, default=BASE)
    parser.add_argument('--editor', type=Path, default=HOME / 'Unity/Hub/Editor/6000.6.8f1/Editor')
    parser.add_argument('--cache', type=Path, default=BASE.parent / '.pkgcache')
    parser.add_argument('--output', type=Path, help='Fresh output directory')
    parser.add_argument('--mode', choices=['both', 'player', 'editor'], default='both')
    parser.add_argument('--jobs', type=int, default=4, help='Parallel registry downloads')
    args = parser.parse_args()
    project = args.project.expanduser().resolve()
    data = args.editor.expanduser().resolve() / 'Data'
    cache = args.cache.expanduser().resolve()
    output = (args.output or BASE / 'deliverables' / 'compile-checks' / datetime.now().strftime('%Y%m%d_%H%M%S_%f')).resolve()
    output.mkdir(parents=True, exist_ok=False)
    os.chdir(project)
    started = time.time()
    manifest = read_json(project / 'Packages/manifest.json')['dependencies']
    locked = read_json(project / 'Packages/packages-lock.json')['dependencies']
    for name, v in manifest.items():
        if name not in locked or locked[name]['version'] != v:
            raise RuntimeError(f'Manifest/lock mismatch for {name}: {v}; resolve packages before checking')
    builtin = data / 'Resources/PackageManager/BuiltInPackages'
    cache.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        packages = dict(pool.map(lambda item: fetch_package(item, builtin, cache), sorted(locked.items())))
    versions = {n: read_json(p / 'package.json')['version'] for n, p in packages.items()}
    versions['Unity'] = '6000.6.8f1'
    csc = next((data / 'DotNetSdk/sdk').glob('*/Roslyn/bincore/csc.dll'))
    compiler = [str(data / 'DotNetSdk/dotnet'), str(csc)]
    # netstandard2.1 is the project's API level 6. Include the Unity compatibility facades.
    system = list((data / 'NetStandard/ref/2.1.0').glob('*.dll'))
    system += list((data / 'NetStandard/compat/2.1.0/shims/netstandard').glob('*.dll'))
    system += list((data / 'BCLExtensions/TargetingPacks/netstandard2.1/ref').glob('*.dll'))
    editor_system = list((data / 'UnityReferenceAssemblies/unity-4.8-api').glob('*.dll')) + list((data / 'UnityReferenceAssemblies/unity-4.8-api/Facades').glob('*.dll'))
    editor_system += list((data / 'BCLExtensions/TargetingPacks/netstandard2.1/ref').glob('*.dll'))
    engine = list((data / 'Managed/UnityEngine').glob('UnityEngine*.dll')) + [data / 'Managed/UnityEngine/Unity.Scripting.dll', data / 'NetStandard/EditorExtensions/System.Runtime.CompilerServices.Unsafe.dll']
    player_managed = data / 'PlaybackEngines/AndroidPlayer/Variations/il2cpp/Managed'
    if not (player_managed / 'UnityEngine.CoreModule.dll').exists():
        raise RuntimeError('Android IL2CPP reference DLLs are missing from the installed editor')
    player_engine = list(player_managed.glob('UnityEngine*.dll')) + [player_managed / 'Unity.Scripting.dll']
    # Unity references an engine module only if its com.unity.modules.* package is in the
    # resolved graph. Module DLLs without a package (CoreModule, SharedInternals...) are always present.
    module_packages = {d.name[len('com.unity.modules.'):] for d in builtin.iterdir() if d.name.startswith('com.unity.modules.')}
    enabled_modules = {n[len('com.unity.modules.'):] for n in locked if n.startswith('com.unity.modules.')}
    def module_enabled(dll):
        stem = dll.stem
        if not (stem.startswith('UnityEngine.') and stem.endswith('Module')):
            return True
        key = stem[len('UnityEngine.'):-len('Module')].lower()
        return key not in module_packages or key in enabled_modules
    disabled = sorted({p.stem for p in engine + player_engine if not module_enabled(p)})
    engine_all = list(engine)
    engine = [p for p in engine if module_enabled(p)]
    player_engine = [p for p in player_engine if module_enabled(p)]
    print(f'Engine modules: {len(enabled_modules)} enabled packages; {len(disabled)} module DLLs excluded', flush=True)
    editor_refs = list((data / 'Managed/UnityEngine').glob('UnityEditor*.dll')) + [data / 'Managed/Unity.CompilationPipeline.Common.dll', data / 'Managed/UnityEditor.Graphs.dll']
    editor_refs += list((data / 'PlaybackEngines/AndroidPlayer').glob('UnityEditor.Android.Extensions.dll'))
    # The root copy of UnityEditor is identical to the module-directory copy.
    if not any(p.name == 'UnityEditor.dll' for p in editor_refs):
        editor_refs += [data / 'Managed/UnityEditor.dll']
    engine_names = {p.stem for p in engine_all + editor_refs}
    engine_names.update(['Unity.Burst', 'Unity.Mathematics', 'Unity.Properties'])
    guids = {}
    units = {}
    dirs = {}
    roots = [('Assets', project / 'Assets')] + sorted(packages.items())
    for owner, root in roots:
        for meta in root.rglob('*.asmdef.meta'):
            m = re.search(r'^guid: (\w+)', meta.read_text(), re.M)
            if m:
                guids[m[1]] = meta.name[:-len('.asmdef.meta')]
        for path in root.rglob('*.asmdef'):
            if any(x.endswith('~') or x.startswith('.') for x in path.relative_to(root).parts):
                continue
            cfg = read_json(path)
            name = cfg['name']
            units[name] = dict(cfg=cfg, owner=owner, path=path, sources=[])
            dirs[path.parent] = name
            m = re.search(r'^guid: (\w+)', path.with_suffix('.asmdef.meta').read_text(), re.M) if path.with_suffix('.asmdef.meta').exists() else None
            if m:
                guids[m[1]] = name
    # asmref folders assign their source to an existing asmdef, including nested roots.
    for owner, root in roots:
        for path in root.rglob('*.asmref'):
            ref = read_json(path)['reference']
            dirs[path.parent] = guids.get(ref[5:], ref) if ref.startswith('GUID:') else ref
    for name in ['Assembly-CSharp', 'Assembly-CSharp-Editor']:
        units[name] = dict(cfg={'name': name, 'references': [], 'allowUnsafeCode': False}, owner='Assets', path=project / 'Assets', sources=[])
    for owner, root in roots:
        for src in source_files(root):
            parent = src.parent
            while parent not in dirs and parent != root:
                parent = parent.parent
            if parent in dirs:
                name = dirs[parent]
                if name in units:
                    units[name]['sources'].append(src)
            elif owner == 'Assets':
                name = 'Assembly-CSharp-Editor' if 'Editor' in src.relative_to(root).parts else 'Assembly-CSharp'
                units[name]['sources'].append(src)
    # Managed plugins only; avoid native plugins, analyzers, and editor-only plugins in player.
    plugins = []
    for owner, root in roots:
        for path in root.rglob('*.dll'):
            if any(x.endswith('~') or x in ('Tests', 'Tests.Editor', 'Tests.Runtime', 'Samples', 'Documentation~') for x in path.relative_to(root).parts):
                continue
            if not managed_dll(path):
                continue
            meta = path.with_suffix('.dll.meta')
            text = meta.read_text() if meta.exists() else ''
            if 'RoslynAnalyzer' in text or 'SourceGenerator' in path.name:
                continue
            plugins.append(path)
    # Newtonsoft also ships with the editor. Package plugin wins if present.
    if not any(p.name == 'Newtonsoft.Json.dll' for p in plugins):
        plugins.append(data / 'Managed/Newtonsoft.Json.dll')
    settings = (project / 'ProjectSettings/ProjectSettings.asset').read_text()
    custom = set()
    match = re.search(r'^  scriptingDefineSymbols:\s*\n((?:    .*\n)*)', settings, re.M)
    if match:
        for target, symbols in re.findall(r'^    (\w+): (.*)$', match[1], re.M):
            if target in ('Android', '7'):
                custom.update(x for x in symbols.strip('"\'').split(';') if x)
    base_defines = set('TEXTCORE_FONT_ENGINE_1_6_OR_NEWER TEXTCORE_FONT_ENGINE_1_5_OR_NEWER UNITY_6000 UNITY_6000_6 UNITY_6000_6_8 UNITY_ANDROID PLATFORM_ANDROID UNITY_64 UNITY_64BIT ENABLE_VR ENABLE_VR_MODULE ENABLE_XR_MODULE ENABLE_INPUT_SYSTEM ENABLE_BURST ENABLE_AUDIO ENABLE_PHYSICS ENABLE_CACHING ENABLE_CLOTH ENABLE_GRID ENABLE_TERRAIN ENABLE_WIND ENABLE_UNITYWEBREQUEST ENABLE_HOLOLENS_MODULE ENABLE_ANIMATION NET_STANDARD_2_0 NET_STANDARD_2_1 NETSTANDARD NETSTANDARD2_1 UNITY_INCLUDE_AR_MODULE UNITY_ENABLE_DETAIL_MESH UNITY_ENABLE_REFLECTION_BUFFERS UNITY_LIGHTMAP_FULL_HDR UNITY_USE_NATIVE_HDR UNITY_COLORSPACE_GAMMA'.split()) | custom
    if re.search(r'^  m_ActiveColorSpace: 1$', settings, re.M):
        base_defines.discard('UNITY_COLORSPACE_GAMMA')
    # Unity's editor always supplies DEBUG/TRACE and UNITY_INCLUDE_TESTS.
    # https://docs.unity.com/en-us/engine/6000.6/manual/programming-environment/script-compilation/conditional-compilation/scripting-symbol-reference
    for major in [5]:
        for minor in range(0, 7):
            base_defines.add(f'UNITY_{major}_{minor}_OR_NEWER')
    for major in range(2017, 2024):
        for minor in range(0, 5):
            base_defines.add(f'UNITY_{major}_{minor}_OR_NEWER')
    for minor in range(0, 7):
        base_defines.add(f'UNITY_6000_{minor}_OR_NEWER')
    all_results = []
    build_hashes = {}
    def build_sha(path):
        if path not in build_hashes:
            build_hashes[path] = sha(path)
        return build_hashes[path]
    fingerprints = {str(p.relative_to(project)): sha(p) for p in source_files(project / 'Assets')}
    config_paths = [project / 'Packages/manifest.json', project / 'Packages/packages-lock.json', project / 'ProjectSettings/ProjectSettings.asset']
    config_paths += [p for pattern in ('*.asmdef', '*.asmref', '*.rsp') for p in (project / 'Assets').rglob(pattern)]
    config_hashes = {str(p.relative_to(project)): sha(p) for p in config_paths}
    (output / 'inputs.json').write_text(json.dumps(dict(project=str(project), head=subprocess.run(['git', 'rev-parse', '--verify', 'HEAD'], text=True, capture_output=True).stdout.strip() or 'unborn', packages={n:dict(version=versions[n], path=str(p)) for n,p in packages.items()}, sources=fingerprints, configuration=config_hashes, compiler_sha256=sha(csc), checker_sha256=sha(Path(__file__))), indent=2))
    for mode in (['player', 'editor'] if args.mode == 'both' else [args.mode]):
        build = output / mode
        build.mkdir()
        defines = base_defines | ({'UNITY_EDITOR', 'UNITY_EDITOR_LINUX', 'ENABLE_MONO', 'DEBUG', 'TRACE', 'UNITY_INCLUDE_TESTS', 'ENABLE_UNITY_COLLECTIONS_CHECKS', 'ENABLE_PROFILER', 'UNITY_ASSERTIONS'} if mode == 'editor' else {'ENABLE_IL2CPP', 'ENABLE_BURST_AOT'})
        active = {}
        for name, unit in units.items():
            cfg = unit['cfg']
            local = set(defines)
            for vd in cfg.get('versionDefines', []):
                if vd['name'] in versions and satisfies(versions[vd['name']], vd['expression']):
                    local.add(vd['define'])
            include = cfg.get('includePlatforms', [])
            exclude = cfg.get('excludePlatforms', [])
            platform = 'Editor' if mode == 'editor' else 'Android'
            if (include and platform not in include) or platform in exclude:
                continue
            if name == 'Assembly-CSharp-Editor' and mode != 'editor':
                continue
            if 'TestAssemblies' in cfg.get('optionalUnityReferences', []) or unit['owner'] == 'com.unity.test-framework.performance' or (unit['owner'] == 'com.unity.test-framework' and mode != 'editor') or name == 'Unity.InputSystem.TestFramework':
                continue
            if unit['owner'] != 'Assets' and ('.Tests.' in name or name.endswith('Tests') or name == 'Unity.Collections.BurstCompatibilityGen' or any(x in ('Tests', 'Tests.Runtime', 'Tests.Editor', 'Samples') for x in unit['path'].parts)):
                continue
            if not constraints(cfg.get('defineConstraints', []), local) or not unit['sources']:
                continue
            active[name] = dict(unit, defines=sorted(local))
        for name, unit in active.items():
            refs = [guids.get(r[5:], r) if r.startswith('GUID:') else r for r in unit['cfg'].get('references', [])]
            # Unity 6.6 retains the historical UGUI reference name as an alias.
            refs = ['UnityEngine.UI' if r == 'Unity.ugui' else r for r in refs]
            if name.startswith('Assembly-CSharp'):
                refs += [n for n,u in active.items() if not n.startswith('Assembly-CSharp') and u['cfg'].get('autoReferenced', True)]
                if name.endswith('-Editor') and 'Assembly-CSharp' in active:
                    refs.append('Assembly-CSharp')
            # Engine-named UGUI is referenced implicitly by Unity 6.6 package compilation.
            if name != 'UnityEngine.UI' and 'UnityEngine.UI' in active:
                refs.append('UnityEngine.UI')
            if mode == 'editor' and name not in ('UnityEngine.UI', 'UnityEditor.UI') and 'UnityEditor.UI' in active:
                refs.append('UnityEditor.UI')
            unit['deps'] = sorted(set(r for r in refs if r in active and r != name))
            # Disabled optional references are legal; unknown GUIDs are recorded for auditing.
            unit['unresolved'] = [r for r in refs if r not in active and r not in engine_names and not any(p.stem == r for p in plugins)]
        results = {}
        pending = set(active)
        while pending:
            ready = sorted(n for n in pending if all(d in results for d in active[n]['deps']))
            if not ready:
                raise RuntimeError(f'Assembly dependency cycle: {sorted(pending)}')
            for name in ready:
                unit = active[name]
                pending.remove(name)
                failed = [d for d in unit['deps'] if results[d]['status'] not in ('ok', 'cached')]
                row = dict(mode=mode, assembly=name, owner=unit['owner'], source_count=len(unit['sources']), unresolved=unit['unresolved'])
                if failed:
                    row.update(status='blocked', dependencies=failed)
                    print(f'[{mode}] BLOCKED {name}: {", ".join(failed)}', flush=True)
                    results[name] = row
                    all_results.append(row)
                    continue
                dll = build / f'{name}.dll'
                refs = (editor_system if mode == 'editor' else system) + ([] if unit['cfg'].get('noEngineReferences') else ((engine_all if (unit['cfg'].get('includePlatforms') == ['Editor'] or name == 'Assembly-CSharp-Editor') else engine) + editor_refs if mode == 'editor' else player_engine))
                refs += [build / f'{d}.dll' for d in unit['deps']]
                selected_plugins = [p for p in plugins if mode == 'editor' or not any(x == 'Editor' for x in p.relative_to(next((root for _,root in roots if p.is_relative_to(root)), data / 'Managed')).parts)]
                if unit['cfg'].get('overrideReferences'):
                    selected_plugins = [p for p in selected_plugins if p.name in unit['cfg'].get('precompiledReferences', [])]
                refs += selected_plugins
                # Prefer first copy of an assembly filename to prevent duplicate metadata identities.
                refs = sorted({p.name: p for p in reversed(refs)}.values(), key=lambda p: p.name)
                flags = ['/nologo', '/target:library', '/nostdlib+', '/langversion:9.0', '/deterministic+', '/debug:portable', '/warn:4', '/utf8output', '/nowarn:0169,0649', '/define:' + ';'.join(unit['defines']), '/out:' + str(dll)]
                flags += ['/unsafe+' if unit['cfg'].get('allowUnsafeCode') else '/unsafe-']
                # Unity does not promote third-party package warnings; project checks do.
                if unit['owner'] == 'Assets':
                    # Unity suppresses reference-version unification warnings (1701/1702).
                    # These arise from shipped netstandard2.0 BCL extensions on netstandard2.1.
                    flags += ['/nowarn:0169,0649,1701,1702', '/warnaserror+']
                for rsp in dict.fromkeys([project / 'Assets/csc.rsp', unit['path'].parent / 'csc.rsp' if unit['path'].suffix == '.asmdef' else project / 'Assets/csc.rsp']):
                    if rsp.exists() and (unit['owner'] == 'Assets' or rsp.parent != project / 'Assets'):
                        flags.extend(shlex.split(rsp.read_text(), comments=True))
                flags += ['/reference:' + str(p) for p in refs]
                flags += [str(p) for p in unit['sources']]
                rsp = build / f'{name}.rsp'
                rsp.write_text('\n'.join('"' + f.replace('"', '\\"') + '"' for f in flags) + '\n')
                # Package compilations are immutable and shared between baseline and live runs.
                key = hashlib.sha256((str(data) + mode + json.dumps(unit['defines']) + str(unit['cfg']) + str([f for f in flags if not f.startswith('/out:') and not f.startswith('/reference:') and not f.endswith('.cs')]) + ''.join(build_sha(p) for p in unit['sources']) + ''.join(build_sha(p) for p in refs)).encode()).hexdigest()
                cached = cache / 'compiled' / key / dll.name
                if unit['owner'] != 'Assets' and cached.exists():
                    import shutil
                    shutil.copy2(cached, dll)
                    row.update(status='cached', log='')
                else:
                    print(f'[{mode}] Compile {name} ({len(unit["sources"])} files)', flush=True)
                    result = subprocess.run(compiler + ['@' + str(rsp)], cwd=project, capture_output=True, text=True)
                    log = result.stdout + result.stderr
                    (build / f'{name}.log').write_text(log)
                    row.update(status='ok' if result.returncode == 0 else 'error', log=log)
                    if result.returncode:
                        print(log[-12000:], flush=True)
                    elif unit['owner'] != 'Assets':
                        import shutil
                        cached.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(dll, cached)
                results[name] = row
                all_results.append(row)
    changed_configs = [p for p,h in config_hashes.items() if not (project / p).exists() or sha(project / p) != h]
    changed = [p for p,h in fingerprints.items() if not (project / p).exists() or sha(project / p) != h]
    added = [str(p.relative_to(project)) for p in source_files(project / 'Assets') if str(p.relative_to(project)) not in fingerprints]
    diagnostics = {}
    pattern = re.compile(r'^(?:(.*?)(?:\((\d+),(\d+)\))?: )?(error|warning) (\w+): (.*)$')
    for row in all_results:
        for line in row.get('log','').splitlines():
            m = pattern.match(line)
            if m:
                file, ln, col, severity, code, message = m.groups()
                diagnostics.setdefault(file or '<compiler>', []).append(dict(mode=row['mode'], assembly=row['assembly'], line=ln, column=col, severity=severity, code=code, message=message))
    summary = dict(project=str(project), output=str(output), elapsed_seconds=round(time.time()-started,2), results=all_results, diagnostics=diagnostics, changed_during_check=changed, added_during_check=added, configuration_changed_during_check=changed_configs)
    (output / 'results.json').write_text(json.dumps(summary, indent=2))
    lines = []
    for file, entries in sorted(diagnostics.items()):
        errors = [e for e in entries if e['severity'] == 'error']
        if errors:
            lines.append(file)
            lines += [f'  [{e["mode"]}] {e["line"] or ""}:{e["column"] or ""} {e["code"]}: {e["message"]}' for e in errors]
    failures = [r for r in all_results if r['status'] in ('error', 'blocked')]
    lines += [f'{"FAIL" if failures else ("INCONCLUSIVE" if changed or added or changed_configs else "PASS")}: {len(all_results)} assemblies across requested modes; {len(failures)} failed/blocked; {summary["elapsed_seconds"]}s.', f'Project sources changed during check: {len(changed)}; added: {len(added)}; configuration changed: {len(changed_configs)}.', f'Results: {output}']
    (output / 'errors-by-file.txt').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines), flush=True)
    return 1 if failures else (2 if changed or added or changed_configs else 0)

if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (RuntimeError, OSError, ValueError, KeyError) as exc:
        print(f'Checker setup error: {exc}', file=sys.stderr)
        raise SystemExit(2)
