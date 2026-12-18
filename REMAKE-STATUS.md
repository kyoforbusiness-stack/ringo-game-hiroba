# デジログ リメイク ステータス

更新: 2026-12-18

## 全22本 実測（着手前）
- 方法: Playwrightローカル（file://）スマホ390px/PC1280pxで全ファイル読み込み＋#stageタップ、静的検索
- 結果: index＋no002〜no022 全て読み込み成功、コンソールエラー0、横はみ出しなし
- 外部スクリプト: なし（indexの calendar-data.js は同一リポジトリ内データのみ）
- 通信（fetch/XHR/WebSocket）: なし
- 重大度メモ: 起動不能・エラー級の破損は実測では確認されず（低）。ただし各ゲームの遊びの成立（判定・リトライ・難易度）は自動実測の範囲外で未検証のため、リメイク時に1本ずつ手動相当チェックを行う（中）

## 進捗
| No | ゲーム | ステータス | 備考 |
|---|---|---|---|
| 001 | リンゴ仕分け | 完成（リメイク済み・公開待ち） | 独立ファイル games/no001.html 化。トップ埋め込みをリンクバナーに置換 |
| 002 | 殴る前に止めろ！ | 修正中（次） | パイロット2本目 |
| 003〜022 | 各ゲーム | 保留（順番待ち） | 原則番号順、深刻な不具合が見つかれば優先 |

## Phase 0 共通土台
- games/_template.html を作成（公開一覧には載せない）
- 状態遷移 TITLE→PLAYING→RESULT、Pointer Events、deltaTime、WebAudio+ミュート、localStorage try-catch、シェア（noopener）、セキュリティ7項目を明記

## No.001 リメイク内容
- 独立ファイル化。理由: 他21本と形式を揃え、トップは「今日は何の日→ゲーム一覧→各ゲーム」の導線に統一。トップの埋め込みJS（約14KB）も削減
- ベスト記録キー appleBest は引き継ぎ（既存記録が消えない）
- 失敗理由を明示（違う箱／落とした）、箱入れ替わりは20個ごとに予告表示付きで確定発生（旧: ランダム）
- FEVERはコンボ5から（旧10）。1プレイが短いうちに届く調整
- テスト: Playwrightスマホ/PC、正解仕分け→スコア加算、3ミス→結果・ランク、もう1回→完全初期化、indexのリンク3箇所・今日は何の日表示、JSエラー0

## 公開待ち（ブラウザ作業）
- GitHub main へアップロード: games/no001.html、games/_template.html、index.html、games.json、REMAKE-PLAN.md、REMAKE-STATUS.md
- 公開URL確認: https://kyoforbusiness-stack.github.io/ringo-game-hiroba/games/no001.html
- 管理Space（ringoshi-fen-ke）に No.001完成／002修正中／003〜022保留 を反映
