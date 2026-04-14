# test_logger.py
import time
from mission_logger import logger

def main():
    print("========== テスト開始 ==========")
    
    # 1. 通常のログ（TXTとSyslogに即座に出力されるはず）
    logger.info("ミッションを開始します。これはINFOログです。")
    logger.warning("バッテリー残量が少し減っています。これはWARNINGです。")
    
    # 2. エラーログ（裏で一時リストに溜まるはず）
    logger.error("通信エラーが発生しました！")
    logger.critical("システムに致命的な障害！")
    
    # 3. ステータスログ（裏で一時リストに溜まるはず）
    logger.status(100)  # ミッション開始などのコードを想定
    logger.status(255)  # エラー終了などのコードを想定

    print("========== ログの書き込み完了。3秒待機します... ==========")
    time.sleep(3)
    
    # 4. SMFへの一括送信（今まで長々と書いていたものがこの1行で終わります）
    print("========== フラッシュ処理（SMFへ送信）を実行 ==========")
    logger.flush_all_to_smf()
    
    print("========== テスト終了 ==========")

if __name__ == "__main__":
    main()