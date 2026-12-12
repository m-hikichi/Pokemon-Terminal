# 公式uv 0.13.13に残るCVE-2023-49092を、上流の暗号依存更新で修正する。
# TODO: 公式uvでCVE-2023-49092が修正されたら、修正版の公式イメージを
# バージョンとダイジェストで指定してuv・uvxを取得する構成に戻す。
# 公式バイナリを使ったイメージ全体のTrivy検査で検出0件を確認したうえで、
# uv-buildステージと.github/patches/uv-reqsign.patchを削除する。
# README・CI・環境検査スクリプトのuvバージョンと説明も合わせて更新する。
FROM rust:1.100.0-alpine3.23@sha256:9577a4edf61be25721f5fa4006ad463b83ea52c0a17c6e6b673c72c794aee738 AS uv-build
RUN apk add --no-cache build-base cmake clang pkgconf git perl \
    && cargo install cargo-auditable --version 0.7.8 --locked
WORKDIR /src
ADD --checksum=sha256:8243b73db97f8f05703cfbae89e35934ebde62e4c4f6d1bc7741f77adf36f9ec https://github.com/astral-sh/uv/archive/refs/tags/0.13.13.tar.gz /tmp/uv.tar.gz
RUN tar -xzf /tmp/uv.tar.gz --strip-components=1 -C /src
COPY .github/patches/uv-reqsign.patch /tmp/uv-reqsign.patch
RUN patch -p1 < /tmp/uv-reqsign.patch \
    && cargo update -p reqsign --precise 0.21.0 \
    && cargo update -p rsa --precise 0.10.0 \
    && cargo tree --locked -p uv -i rsa@0.10.0
# 依存情報を埋め込み、再ビルドしたバイナリもTrivyの検査対象にする。
RUN --mount=type=cache,id=pokemon-uv-fixed-target,target=/src/target,sharing=locked \
    CARGO_BUILD_JOBS=2 cargo auditable build --locked --profile fast-build --bin uv --bin uvx \
    && CARGO_BUILD_JOBS=2 cargo test --locked --profile fast-build -p uv-auth --lib \
    && mkdir -p /out \
    && cp target/fast-build/uv target/fast-build/uvx /out/

FROM alpine:3.23
COPY --from=uv-build /out/uv /out/uvx /usr/local/bin/

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_PYTHON_DOWNLOADS=never \
    UV_TOOL_DIR=/opt/uv-tools \
    UV_TOOL_BIN_DIR=/usr/local/bin

# 通常利用と同じuvによる導入に合わせ、Alpine公式のPython 3.12を使用する。
# パッケージの導入はuvで行うため、別パッケージのpy3-pipは追加しない。
RUN apk upgrade --no-cache \
    && apk add --no-cache ca-certificates 'python3~3.12' \
    && python3 -c 'import sys; assert sys.version_info[:2] == (3, 12), sys.version'

WORKDIR /app
COPY setup.py pyproject.toml README.md LICENSE package.json requirements-test.txt /app/
COPY pokemonterminal /app/pokemonterminal

RUN uv tool install --python 3.12 . \
    && uv pip freeze --python /opt/uv-tools/pokemon-terminal/bin/python --exclude pokemon-terminal > /tmp/runtime-requirements.txt \
    && uv pip install --python /opt/uv-tools/pokemon-terminal/bin/python --constraint /tmp/runtime-requirements.txt -r requirements-test.txt

WORKDIR /checks
COPY tests /checks/tests
COPY scripts /checks/scripts
CMD ["/opt/uv-tools/pokemon-terminal/bin/python", "-m", "pytest", "tests", "-q"]
