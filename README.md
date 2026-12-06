# iamtalkernote 안드로이드

📘 **[사용 설명서](https://github.com/iamtalker/iamtalkernote/blob/main/docs/manual.md)** — 컴퓨터·폰 사용법과 동기화 연결, 문제 해결(앱 설정 → 정보 / 동기화 마법사에서도 열립니다).

> **짝이 되는 저장소 — 개발할 때는 둘 다 읽으세요.** 데스크톱 앱 [iamtalkernote](https://github.com/iamtalker/iamtalkernote)의 README 와 docs/sync-design.md 를 함께 보세요. 두 앱은 같은 노트 폴더의 파일 형식(머리말, `태그:` 줄, `.history/`, `.trash/`, `.resources/`)을 공유하므로 한쪽을 바꾸면 다른 쪽도 확인해야 합니다.

[iamtalkernote](https://github.com/iamtalker/iamtalkernote)(윈도 노트·문서 앱)의 안드로이드 짝입니다. 컴퓨터의 iamtalkernote 와 **같은 노트 폴더(마크다운 파일)** 를 폰에서 읽고 고치는 앱입니다. 현재 **1.4.67** 입니다. 개발 PC 의 에뮬레이터(안드로이드 14)와 사용자의 폰에서 확인하며 고칩니다.

변경 기록은 [CHANGELOG.md](CHANGELOG.md).

## 설치
[Releases](https://github.com/iamtalker/iamtalkernote-android/releases) 의 `iamtalkernote-android.apk` 를 폰에 받아 설치합니다(출처를 알 수 없는 앱 설치 허용 필요). 디버그 서명이라 스토어 업데이트는 없고, 새 버전은 같은 방법으로 덮어 설치합니다.

## 동기화
- 앱에 든 **Syncthing** 이 파일을 전송하고 이 앱은 같은 폴더를 읽고 씁니다. 자체 서버가 없고 노트 파일이 원본입니다. 설정 → 동기화 → 동기화 켜기 → 컴퓨터의 [폰 연결하기…] 큐알을 찍습니다. 단계별 순서는 [사용 설명서](https://github.com/iamtalker/iamtalkernote/blob/main/docs/manual.md#25-동기화컴퓨터와-폰).
- 엔진 파일이 없는 빌드(직접 빌드 등)만 예전 Syncthing-Fork 마법사(`ForkSync.kt`·`SyncWizard.kt`)를 씁니다.
- 컴퓨터가 정한 방향은 노트 폴더의 `.sync/policy.json` 으로 전달되고, 폰 앱이 읽어 폴더 종류(보내기/받기/양방향)를 맞춥니다.
- **새 정책(노트 폴더 하나·방향 하나, 컴퓨터 앱의 다음 버전)** — 정책에 `simple` 이 있으면(1.3.5 부터) 폰 앱이 ① 노트 폴더 Syncthing 폴더의 제외 목록을 컴퓨터와 같게 맞추고(`ForkSync.ignoreLines`, 컴퓨터 `syncpolicy.plan` 과 같은 규칙), ② 쓸 일 없어진 옛 폴더(미디어·가져온 요약·이력·휴지통·노트북, ID 의 종류가 med/imp/his/tra/not)는 받지 않고 이미 있으면 Fork 설정에서 지우며(폰의 파일은 그대로), ③ Fork 에 등록된 노트 폴더의 경로가 앱의 노트 폴더와 다르면 알려 줍니다(경로만 바꾸면 파일이 사라진 것으로 보고 삭제를 전할 수 있어 자동으로 바꾸지 않고, 폴더를 지우고 다시 받게 안내). 옛 정책은 그대로 동작합니다.
- 같은 노트를 양쪽에서 고치면 `…sync-conflict-…md` 복사본이 생기고, 앱의 *동기화 충돌* 화면에서 합칩니다.
- 용량: 미디어가 수 GB 면 SD 카드를 컴퓨터에 꽂아 `.resources` 를 복사해 두는 편이 빠릅니다. 이력(`.history`)·휴지통(`.trash`)은 파일이 많아 문서가 다 맞춰진 뒤에 켭니다.

## 빌드
JDK 17 + Android SDK(34)가 필요합니다. 한글 경로에서도 빌드되도록 `gradle.properties` 에 `android.overridePathCheck=true` 를 켜 두었습니다.

```
cd iamtalkernote-android
./gradlew assembleDebug        # → app/build/outputs/apk/debug/app-debug.apk
```

릴리스는 `app/build.gradle.kts` 의 버전을 올려 커밋한 뒤 `py -3 tools/release.py --publish --notes notes.md` 로 합니다(`--publish` 없이는 시험·빌드·서명·APK 검사만). 디버그 빌드·다른 서명 키·엔진 없는 APK 는 게시하지 않습니다.

**배포용 APK 는 release 빌드**입니다(디버그 빌드는 몇 배 느립니다): `./gradlew assembleRelease` 뒤 `zipalign` 하고 `apksigner` 로 `~/.android/debug.keystore` 서명(기존 설치에 덮어 설치되게 키를 바꾸지 않습니다).

단위 시험(`./gradlew testDebugUnitTest`)은 한글 경로에서는 클래스를 못 찾으니 영문 경로 사본에서 돌립니다.

`local.properties` 의 `sdk.dir` 은 사용자마다 달라서 저장소에 없습니다(환경 변수 `ANDROID_HOME` 도 됩니다).

내장 동기화를 쓰려면 Syncthing-Fork 릴리스 APK 의 `lib/<abi>/libsyncthingnative.so` 를 `app/src/main/jniLibs/<abi>/` 에 두세요([prototypes/syncthing-embed](prototypes/syncthing-embed/README.md) 참고). 없으면 Fork 마법사를 씁니다.

## 현재 상태 · 다음 작업 (2026-12-06)
- 안드로이드 **[v1.4.67](https://github.com/iamtalker/iamtalkernote-android/releases/tag/v1.4.67)** (versionCode 89). 변경 내용과 확인 결과는 CHANGELOG.md 의 1.4.67 항목에 있습니다. 앱 동작은 1.4.66 과 같습니다.
- **1.4.67 검증:** 단위 시험 132개 통과, `tools/release.py` 로 release 빌드·서명·APK 검사.
- **1.4.66 검증:** 단위 시험 132개 통과, 에뮬레이터에서 실행 확인. 이동·휴지통의 목록 즉시 반영과 실제 폰은 아직 확인하지 않았습니다.
- **1.4.65 검증:** 단위 시험 132개 통과, 에뮬레이터에서 재생 중 막대 이동 확인. `.resources` 로컬 동영상과 실제 폰에서는 아직 확인하지 않았습니다.
- **1.4.60 검증:** 단위 시험 126개 통과. 색인 표 옮기기는 PC 의 SQLite 로만 확인했습니다. 에뮬레이터와 실제 폰에서 업데이트 뒤 첫 실행(표 옮기기)과 목록 읽기 시간은 아직 확인하지 않았습니다.
- **1.4.59 검증:** 단위 시험 126개 통과. 루리웹 모바일 페이지를 앱 규칙으로 돌려 본문만 나오는 것을 확인했습니다. 실제 폰에서 공유 클리핑이 깨끗하게 되는지는 아직 확인하지 않았습니다.
- **1.4.58 검증:** 단위 시험 121개 통과. 에뮬레이터에서 웃긴대학 노트의 그림 표시와 드로어 루트 숫자(8010)를 확인했습니다. 카페·트위터 노트 그림과 실제 폰 동작은 아직 확인하지 않았습니다.
- **폰에서 확인할 것:** 공유 저장 창의 "노트북" 값이 저장 위치를 정합니다. 루트(맨 위)로 저장되는 경우가 남아 있으니 저장 전에 노트북을 확인하세요. 기본 위치는 사용자가 고르는 방식 그대로입니다.
- **아직 안 되는 것:** 목록 항목(`- ![…]`) 안의 그림과 표 안의 그림은 표시되지 않습니다. 인터넷 그림(`http`)도 여전히 표시되지 않습니다.
- **하지 않은 개선(2026-11-12 조사):**
  - 노트 훑기(`NoteRepo.scanFast`)가 파일마다 상태를 3번 묻습니다. `Files.readAttributes` 한 번으로 바꿔 재 보니 에뮬레이터 앱 안 폴더에서는 오히려 느려져(1.5초 → 2.7초) 그대로 두었습니다(2026-12-06). 실제 폰·공유 저장소에서는 재지 않았습니다.
  - 본문 사본을 30만 자에서 자르고 2MB 넘는 노트는 본문을 색인하지 않습니다. PC 는 제한이 없어 본문 검색 결과가 다를 수 있습니다.
  - 릴리스 빌드는 코드 줄이기(`isMinifyEnabled`)가 꺼져 있고 디버그 서명입니다. Play Store 배포 전에 정해야 합니다.
  - `.gitattributes` 에 `gradlew`·`*.bat` 만 있어 `.kt` 파일에 줄바꿈 경고(LF → CRLF)가 나옵니다.
  - 자동 검사(CI)가 없습니다.

## 프로토타입
- [`prototypes/syncthing-embed`](prototypes/syncthing-embed) — Syncthing 을 이 앱 안에 내장해 직접 실행하는 시험 앱(에뮬레이터에서 동작 확인, 실제 폰·포그라운드 서비스는 아직).

## 라이선스
제3자 소프트웨어(Syncthing MPL-2.0, AndroidX·Kotlin Apache-2.0 등)의 저작권·라이선스 전문은 [`app/src/main/assets/THIRD_PARTY_NOTICES.md`](app/src/main/assets/THIRD_PARTY_NOTICES.md) 에 있고 앱의 설정 → 정보 → *오픈소스 라이선스* 에서 봅니다.

[PolyForm Noncommercial License 1.0.0](LICENSE) (비상업).
