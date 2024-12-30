from .uploadPicture import PictureUploader
from .txtUploader import TXTUploader
from .mdUploader import MDUploader
from .docUploader import DOCUploader
from .pdfUploader import PDFUploader

class StrategySelector:
    def __init__(self):
        self.strategies = {
            '.jpg': PictureUploader,
            '.jpeg': PictureUploader,
            '.png': PictureUploader,
            '.gif': PictureUploader,
            '.txt': TXTUploader,
            '.md': MDUploader,
            '.doc': DOCUploader,
            '.docx': DOCUploader,
            '.pdf': PDFUploader
        }

    def get_uploader(self, file_ext: str):
        uploader_class = self.strategies.get(file_ext.lower())
        if not uploader_class:
            raise ValueError(f"Unsupported file extension: {file_ext}")
        return uploader_class()
