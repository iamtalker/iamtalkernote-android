"""안드로이드 릴리스: 확인 → 단위 시험 → release APK → 서명 → APK 검사 → (--publish 일 때만) 태그·push·GitHub 릴리스.

    py -3 tools/release.py                          시험·빌드·검사까지만(밖에 아무것도 올리지 않는다)
    py -3 tools/release.py --publish --notes n.md   위를 모두 통과하면 게시

버전(app/build.gradle.kts)은 미리 올려 커밋해 둔다. 디버그 빌드·다른 서명 키·엔진 없는 APK 는 게시하지 않는다.
"""
import argparse
import glob
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = r"C:\Users\Public\iat-release"   # 한글 경로에서는 단위 시험이 클래스를 못 찾아 영문 경로 사본에서 빌드한다(이 폴더는 이 스크립트 전용)
APK = "iamtalkernote-android.apk"
CERT = "4bb3814ccb4d95b5f1eacccc1dfe34d62fbadc04d85905d4df4f3a9b1d8d4ebb"   # 지금까지 배포한 서명. 바뀌면 덮어 설치가 안 된다
ENGINE = os.path.join("app", "src", "main", "jniLibs", "arm64-v8a", "libsyncthingnative.so")


def stop(msg):
    sys.exit("중단: " + msg)


def must(*cmd, cwd=ROOT):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        stop(" ".join(cmd) + "\n" + (r.stdout + r.stderr)[-3000:])
    return r.stdout.strip()


def check_repo(tag):
    if must("git", "branch", "--show-current") != "main":
        stop("main 가지에서 실행하세요")
    if must("git", "status", "--porcelain", "--untracked-files=no"):
        stop("커밋하지 않은 변경이 있습니다")
    if must("git", "tag", "--list", tag):
        stop(tag + " 태그가 이미 있습니다(app/build.gradle.kts 의 버전을 올리세요)")


def sdk_dir():
    path = os.path.join(ROOT, "local.properties")
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as f:
            m = re.search(r"^sdk\.dir=(.+)$", f.read(), re.M)
        if m:
            return m.group(1).strip().replace("\\:", ":").replace("\\\\", "\\")
    return os.environ.get("ANDROID_HOME") or stop("local.properties 의 sdk.dir 또는 ANDROID_HOME 이 필요합니다")


def copy_sources():
    if os.path.isdir(WORK):
        shutil.rmtree(WORK)
    skip = shutil.ignore_patterns(".git", ".gradle", "build", "*.apk", "prototypes")
    shutil.copytree(ROOT, WORK, ignore=skip)


def unit_tests():
    total = bad = 0
    for path in glob.glob(os.path.join(WORK, "app", "build", "test-results", "testReleaseUnitTest", "*.xml")):
        s = ET.parse(path).getroot()
        total += int(s.get("tests"))
        bad += int(s.get("failures")) + int(s.get("errors"))
    if not total or bad:
        stop("단위 시험 %d개 중 %d개 실패" % (total, bad))
    return total


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--publish", action="store_true", help="태그·push·GitHub 릴리스까지")
    ap.add_argument("--notes", help="릴리스 설명 파일(--publish 에 필요)")
    a = ap.parse_args()
    if a.publish and not (a.notes and os.path.isfile(a.notes)):
        stop("--publish 에는 --notes 파일이 필요합니다")
    with open(os.path.join(ROOT, "app", "build.gradle.kts"), encoding="utf-8") as f:
        gradle = f.read()
    version = re.search(r'versionName = "([^"]+)"', gradle).group(1)
    code = re.search(r"versionCode = (\d+)", gradle).group(1)
    tag = "v" + version
    if a.publish:   # 오래 걸리는 단계 앞에서 먼저 걸러 낸다
        check_repo(tag)
    if not os.path.isfile(os.path.join(ROOT, ENGINE)):
        stop("동기화 엔진 파일이 없습니다: " + ENGINE)
    sdk = sdk_dir()
    tools = sorted(glob.glob(os.path.join(sdk, "build-tools", "*")), key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]
    copy_sources()
    print("단위 시험·release 빌드 중…", flush=True)
    must(os.path.join(WORK, "gradlew.bat"), "--offline", "-q", "testReleaseUnitTest", "assembleRelease", cwd=WORK)
    total = unit_tests()
    aligned = os.path.join(WORK, "aligned.apk")
    apk = os.path.join(WORK, APK)
    signer = os.path.join(tools, "apksigner.bat")
    must(os.path.join(tools, "zipalign.exe"), "-f", "4", os.path.join(WORK, "app", "build", "outputs", "apk", "release", "app-release-unsigned.apk"), aligned)
    must(signer, "sign", "--ks", os.path.join(os.path.expanduser("~"), ".android", "debug.keystore"), "--ks-pass", "pass:android",
         "--key-pass", "pass:android", "--ks-key-alias", "androiddebugkey", "--out", apk, aligned)   # 안드로이드 공용 디버그 키의 정해진 암호
    if CERT not in must(signer, "verify", "--print-certs", apk):
        stop("서명 키가 지금까지와 다릅니다")
    badge = must(os.path.join(tools, "aapt.exe"), "dump", "badging", apk)
    if "application-debuggable" in badge:
        stop("디버그 빌드입니다")
    if "versionCode='%s' versionName='%s'" % (code, version) not in badge:
        stop("APK 의 버전이 build.gradle.kts 와 다릅니다")
    if "lib/arm64-v8a/libsyncthingnative.so" not in must(os.path.join(tools, "aapt.exe"), "list", apk):
        stop("APK 에 동기화 엔진이 없습니다")
    with open(apk, "rb") as f:
        sha = hashlib.sha256(f.read()).hexdigest()
    print("\n%s (버전 코드 %s) 준비 완료: 단위 시험 %d개 통과\n%s\nSHA-256 %s" % (tag, code, total, apk, sha))
    if not a.publish:
        print("게시하지 않았습니다(--publish 없음)")
        return
    check_repo(tag)
    with open(a.notes, encoding="utf-8") as f:
        body = f.read().rstrip() + "\n\nSHA-256 (`%s`): `%s`\n" % (APK, sha)
    notes = os.path.join(tempfile.mkdtemp(prefix="iat-notes-"), "notes.md")
    with open(notes, "w", encoding="utf-8") as f:
        f.write(body)
    must("git", "tag", tag)
    must("git", "push", "origin", "main", tag)
    print(must("gh", "release", "create", tag, apk, "--verify-tag", "--latest", "--title", "iamtalkernote Android " + tag, "--notes-file", notes))


if __name__ == "__main__":
    main()
