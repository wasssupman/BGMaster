#!/bin/zsh
# Paint the theme textures with Codex, 4 at a time. Usage: run_codex_textures.sh name1 name2 ...
R=/Users/sy/dev/BGMaster-run3
S=/Users/sy/.claude/plugins/cache/openai-codex/codex/1.0.6/scripts/codex-companion.mjs
P=$R/ArtSource/CartoonSubway/Source/tex_prompts
mkdir -p $P/logs
cd $R
one() {
  node $S task --write --fresh "$(cat $P/$1.md)" > $P/logs/$1.log 2>&1
  echo "done $1 $(ls $R/ArtSource/CartoonSubway/Textures/raw/$1.png 2>/dev/null)"
}
i=0
for n in "$@"; do
  one $n &
  i=$((i+1))
  if (( i % 4 == 0 )); then wait; fi
done
wait
