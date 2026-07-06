# Education Sim Local

複数の生徒AI、教師AI、ルールベース評価、外部知識状態更新を使った、中学数学の一次方程式向け教育シミュレーションMVPです。

## 方針

- 外部の有料LLM APIに依存しません。
- デフォルトの `dummy` モードでは LLM なしで最後まで実験が動きます。
- LLM は発話生成だけに使う設計です。
- 実験制御、正誤判定、誤答分類、状態更新、ログ保存は Python が担当します。
- 生徒の学習はモデル重みではなく、外部の `knowledge_state` などのパラメータ更新で表現します。

## セットアップ: VSCode / ローカル

```powershell
cd education-sim-local
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run_experiment.py
pytest
```

出力は `logs/` に保存されます。

- `linear_equation_mvp.jsonl`: 全イベントログ
- `linear_equation_mvp.csv`: 分析用CSV
- `linear_equation_mvp_report.md`: Markdownレポート

## セットアップ: Google Colab

1. このプロジェクトを Colab にアップロードするか、Google Drive に置きます。
2. `colab_run.ipynb` を開きます。
3. セルを上から実行します。

GPU がない場合でも `dummy` モードで動作します。

## 設定

- `configs/students.yaml`: 生徒プロファイル
- `configs/problems.yaml`: 問題、正答、対象スキル、誤答分類情報
- `configs/experiment.yaml`: 実験条件、モデルバックエンド、出力先

`model_backend` は現在 `dummy` と `transformers` を選べます。`transformers` は任意で、別途 `transformers` のインストールが必要です。

## 実験フロー

1. 事前テスト
2. 授業介入
3. 事後テスト
4. JSONL / CSV / Markdown 出力

生徒は逐次実行されます。

## テスト

```powershell
pytest
```

主な対象:

- 数値回答の抽出と正誤判定
- ルールベース誤答分類
- 外部知識状態の更新

