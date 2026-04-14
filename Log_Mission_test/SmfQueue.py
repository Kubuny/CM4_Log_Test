from collections import deque
from enum import Enum
from typing import List, Tuple


class DataType(Enum):
#   DATA_TYPE_NAME          = (size_area ,  body_area, data_type_flag)
    CHIBANY_THUMBNAIL_IMAGE = (0x03820000, 0x03821000, 0x70)
    CHIBANY_MAIN_IMAGE      = (0x03C21000, 0x03C22000, 0x71)
    CHIBANY_VIDEO           = (0x04022000, 0x04023000, 0x72)
# ===========================================================
    POLLEN_THUMBNAIL_IMAGE  = (0x04423000, 0x04424000, 0x73)
    POLLEN_MAIN_IMAGE       = (0x04824000, 0x04825000, 0x74)
    # 意図的にCHIBANY_VIDEOと同一アドレスを共有 (動画は同一領域に保存する設計)
    POLLEN_VIDEO            = (0x04022000, 0x04023000, 0x72)
# ===========================================================
    CAM_MCU_LOG             = (0x04C30000, 0x04C31000, 0x7F)


class SmfQueue:
    """
    Queue of photos to be saved in SMF passed
    from Mission class to DataCopy class
    """

    # Singleton pattern
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        if not hasattr(self, "_smf_data"):
            self._smf_data: deque[Tuple[DataType, List[str]]] = deque()
            self._data_type_flags: List[int] = []

    def append(self, data_type: DataType, path_list: List[str]) -> None:
        if not isinstance(data_type, DataType):
            raise TypeError("[WARN] first argument must be 'DataType'")
        if not isinstance(path_list, list):
            raise TypeError("[WARN] second argument must be 'list'")
        if not all(isinstance(path, str) for path in path_list):
            raise TypeError("[WARN] second argument list elements must be 'str'")
        self._smf_data.append(
            (data_type, path_list),
        )
        self._data_type_flags.append(data_type.value[2])

    def pop(self) -> Tuple[DataType, deque[str]]:
        data_type, path_list = self._smf_data.popleft()
        return data_type, path_list

    def is_empty(self) -> bool:
        return not self._smf_data

    def get_data_type_flags(self) -> List[int]:
        return self._data_type_flags
