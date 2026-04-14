# mission_logger.py
import os
import sys
import logging
import struct
import tempfile
from datetime import datetime
from logging.handlers import RotatingFileHandler

# SMF Queueのインポート（テスト環境でSmfQueue.pyが無い場合でも動くようにモック化の保険をかけています）
try:
    from SmfQueue import SmfQueue, DataType
except ImportError:
    print("WARNING: SmfQueue not found. Using Mock for testing.")
    class DataType:
        CAM_MCU_LOG = "CAM_MCU_LOG"
    class SmfQueue:
        def is_empty(self): return True
        def append(self, data_type, file_paths):
            print(f"\n[Mock SmfQueue] 以下のファイルを {data_type} としてキューに追加しました:")
            for p in file_paths: print(f"  -> {p}")

LOG_FILE_PATH = "/home/gardens/MMJ/mission_log.txt"
STATUS_LEVEL_NUM = 25
logging.addLevelName(STATUS_LEVEL_NUM, "STATUS")

def status(self, message, *args, **kws):
    if self.isEnabledFor(STATUS_LEVEL_NUM):
        self._log(STATUS_LEVEL_NUM, message, args, **kws)

logging.Logger.status = status

# ==========================================
# 1. エラーハンドラ
# ==========================================
class SmfErrorHandler(logging.Handler):
    def __init__(self):
        super().__init__()
        self.error_messages = []

    def emit(self, record):
        if record.levelno >= logging.ERROR:
            self.error_messages.append(self.format(record))

    def flush_errors_to_file(self) -> list[str]:
        if not self.error_messages:
            return []
        saved_file_paths = []
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            temp_dir = tempfile.gettempdir()
            log_path = os.path.join(temp_dir, f"error_{timestamp}.log")
            with open(log_path, "w", encoding='utf-8') as f:
                for error_msg in self.error_messages:
                    f.write(error_msg + "\n")
            saved_file_paths.append(log_path)
            self.error_messages.clear()
        except Exception as e:
            print(f"CRITICAL ERROR in SmfErrorHandler: {e}")
        return saved_file_paths

# ==========================================
# 2. ステータスハンドラ
# ==========================================
class SmfStatusCodeHandler(logging.Handler):
    def __init__(self):
        super().__init__()
        self.status_codes = []

    def emit(self, record):
        if record.levelno == STATUS_LEVEL_NUM:
            try:
                code = int(record.getMessage())
                self.status_codes.append(code)
            except ValueError:
                pass

    def flush_status_to_file(self) -> list[str]:
        if not self.status_codes:
            return []
        saved_file_paths = []
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            temp_dir = tempfile.gettempdir()
            log_path = os.path.join(temp_dir, f"status_{timestamp}.bin")
            with open(log_path, "wb") as f:
                for code in self.status_codes:
                    f.write(struct.pack('>H', code))
            saved_file_paths.append(log_path)
            self.status_codes.clear()
        except Exception as e:
            print(f"CRITICAL ERROR in SmfStatusCodeHandler: {e}")
        return saved_file_paths

# ==========================================
# 3. セットアップ＆フラッシュ関数
# ==========================================
def setup_logger():
    root_logger = logging.getLogger()
    root_logger.handlers = []

    logger = logging.getLogger('MissionLogger')
    logger.setLevel(logging.INFO)

    log_dir = os.path.dirname(LOG_FILE_PATH)
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)                

    # txtファイル出力
    file_handler = RotatingFileHandler(LOG_FILE_PATH, maxBytes=5*1024*1024, backupCount=2, mode='a', encoding='utf-8')
    file_formatter = logging.Formatter('[+%(relativeCreated)08dms] %(levelname)s - %(message)s')
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)

    # コンソール(標準出力/cronなら無視される)
    stream_handler = logging.StreamHandler(sys.stdout)
    stream_formatter = logging.Formatter('%(message)s')
    stream_handler.setFormatter(stream_formatter)
    logger.addHandler(stream_handler)

    # Syslog (journalctl用)
    if sys.platform.startswith('linux'):
        try:
            from logging.handlers import SysLogHandler
            syslog_handler = SysLogHandler(address='/dev/log')
            syslog_formatter = logging.Formatter('MissionLogger: %(levelname)s - %(message)s')
            syslog_handler.setFormatter(syslog_formatter)
            logger.addHandler(syslog_handler)
        except Exception as e:
            print(f"WARNING: Syslog logging disabled. Error: {e}")
    
    # カスタムハンドラの追加
    smf_error_handler = SmfErrorHandler()
    smf_error_handler.setLevel(logging.ERROR)
    smf_error_formatter = logging.Formatter('[+%(relativeCreated)08dms] FATAL ERROR - %(message)s')
    smf_error_handler.setFormatter(smf_error_formatter)
    logger.addHandler(smf_error_handler)

    smf_status_handler = SmfStatusCodeHandler()
    smf_status_handler.setLevel(STATUS_LEVEL_NUM)
    logger.addHandler(smf_status_handler)

    # === 【新機能】一括フラッシュメソッドをロガーに直接生やす ===
    def flush_all_to_smf():
        logger.info("--- Flushing collected handlers to SMF queue ---")
        try:
            for handler in logger.handlers:
                # ステータスコードのフラッシュ
                if isinstance(handler, SmfStatusCodeHandler):
                    status_log_paths = handler.flush_status_to_file()
                    if status_log_paths:
                        SmfQueue().append(DataType.CAM_MCU_LOG, status_log_paths)
                        logger.info(f"Appended {len(status_log_paths)} status log file(s).")
                
                # エラーコードのフラッシュ
                elif isinstance(handler, SmfErrorHandler):
                    error_log_paths = handler.flush_errors_to_file()
                    if error_log_paths:
                        SmfQueue().append(DataType.CAM_MCU_LOG, error_log_paths)
                        logger.info(f"Appended {len(error_log_paths)} error log file(s).")
        except Exception as e:
            logger.error(f"!!! CRITICAL: Failed during final handler flush: {e}", exc_info=True)

    # loggerインスタンスにメソッドとして追加
    logger.flush_all_to_smf = flush_all_to_smf

    return logger

# グローバルなロガーインスタンスを作成
logger = setup_logger()