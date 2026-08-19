# Lỗi: 
# Cách lấy phần mở rộng file sai
# Nguy cơ ghi đè file
# Không tạo thư mục lưu trữ
# Không kiểm tra file rỗng và dung lượng lớn
# Không chuẩn hóa mã môn học và loại tài liệu

# Sửa 
import uuid
from pathlib import Path
from fastapi import FastAPI, File, Form, UploadFile, HTTPException

app = FastAPI()
UPLOAD_FOLDER = Path("storage/documents")

ALLOWED_EXTENSIONS = {".pdf", ".doc", ".docx", ".ppt", ".pptx"}
ALLOWED_DOC_TYPES = {"lecture", "assignment", "reference"}
MAX_SIZE_MB = 10 * 1024 * 1024  

@app.post("/documents")
async def upload_document(
    title: str = Form(...),
    course_code: str = Form(...),
    document_type: str = Form(...),
    description: str = Form(""),
    document: UploadFile = File(...),
):
    normalized_course_code = course_code.strip().upper()

    if document_type not in ALLOWED_DOC_TYPES:
        raise HTTPException(status_code=400, detail="Document type is not allowed")

    original_filename = document.filename or "unknown"
    extension = Path(original_filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="File type is not allowed")

    stored_filename = f"{uuid.uuid4().hex}{extension}"
    
    UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
    file_path = UPLOAD_FOLDER / stored_filename

    file_size = 0
    try:
        with open(file_path, "wb") as output_file:
            while chunk := await document.read(1024 * 1024):
                file_size += len(chunk)
                if file_size > MAX_SIZE_MB:
                    output_file.close()
                    file_path.unlink(missing_ok=True)
                    raise HTTPException(status_code=400, detail="File size exceeds 10MB")
                output_file.write(chunk)
        
        if file_size == 0:
            file_path.unlink(missing_ok=True)
            raise HTTPException(status_code=400, detail="Empty file is not allowed")
            
    except HTTPException:
        raise
    except Exception:
        file_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail="Internal server error")

    return {
        "success": True,
        "data": {
            "title": title,
            "course_code": normalized_course_code,
            "document_type": document_type,
            "description": description,
            "original_filename": original_filename,
            "stored_filename": stored_filename,
            "file_path": str(file_path),
        },
    }