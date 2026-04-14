# myapp.py
import logging
import sys
import time

# 標準出力へログを流す設定
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s:%(name)s:%(message)s',
    stream=sys.stdout
)

logger = logging.getLogger(__name__)

def main():
    logger.info('--- 20秒カウントアップを開始します ---')
    
    # 1から20まで、1秒に1回ログを出力
    for i in range(1, 21):
        logger.info(f'カウント: {i}秒')
        time.sleep(1)
        
    logger.info('--- 20秒経過しました。プログラムを終了します ---')

if __name__ == '__main__':
    main()
