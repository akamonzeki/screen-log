"""CLI。

  python -m screenlog serve                  受信 API を起動する
  python -m screenlog summary run [--date D]      (マイルストーン 5)
  python -m screenlog summary dry-run [--date D]  (マイルストーン 5)
"""
import argparse
import sys


def main() -> int:
    p = argparse.ArgumentParser(prog="screenlog")
    sub = p.add_subparsers(dest="cmd", required=True)
    serve = sub.add_parser("serve", help="受信 API を起動する")
    serve.add_argument("--host", default="0.0.0.0")  # コンテナ内。公開範囲は compose の ports で絞る
    serve.add_argument("--port", type=int, default=8000)
    summary = sub.add_parser("summary", help="日次サマリー(未実装)")
    summary.add_argument("action", choices=["run", "dry-run"])
    summary.add_argument("--date", help="YYYY-MM-DD(現地日付)")
    args = p.parse_args()

    if args.cmd == "serve":
        import uvicorn

        from .app import create_app
        uvicorn.run(create_app(), host=args.host, port=args.port, proxy_headers=False)
        return 0
    print("summary はまだ実装されていません(マイルストーン 5)", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
