# iamtalkernote 안드로이드

먼저 README.md 와 CHANGELOG.md 를 읽는다. 짝 저장소: ../iamtalkernote (PC 앱, README 와 docs/sync-design.md). 노트 파일 형식을 공유하므로 한쪽을 바꾸면 다른 쪽도 확인.

## 시험·빌드
- 단위 시험은 한글 경로에서 클래스를 못 찾는다. `tools/release.py` 가 `C:\Users\Public\iat-release` 사본에서 돌린다(이 폴더는 스크립트 전용).
- 동기화 엔진 `app/src/main/jniLibs/arm64-v8a/libsyncthingnative.so` 는 gitignore 대상이다. 없으면 릴리스가 중단된다.

## 릴리스
- `tools/release.py` 로 한다. 배포용은 반드시 release 빌드이고(디버그는 몇 배 느리다), 기존 설치에 덮어 설치되도록 서명 키를 바꾸지 않는다(스크립트가 검사).
- `app/build.gradle.kts` 의 versionCode·versionName 을 올려 커밋한 뒤 `py -3 tools/release.py`(시험·빌드·서명·APK 검사까지만). 게시는 `--publish --notes 파일.md`.
- 사용자가 릴리스·push 를 명시적으로 요청하기 전에는 `--publish` 를 하지 않는다.
- 릴리스 뒤 CHANGELOG.md 에 항목을 추가하고 README 의 현재 버전·상태를 갱신한다.
