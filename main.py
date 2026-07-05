from datetime import datetime
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

app = FastAPI()

promo_codes_db = {
    "SUMMER25": {"code": "SUMMER25", "discount_rate": 0.15, "max_budget": 50000000, "is_active": True},
    "WELCOME50": {"code": "WELCOME50", "discount_rate": 0.50, "max_budget": 10000000, "is_active": False}
}

class PromoPublic(BaseModel):
    code: str
    discount_rate: float

@app.exception_handler(HTTPException)
async def global_http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "statusCode": exc.status_code,
            "data": None,  # Thất bại data = None
            "error": exc.detail,  # Chi tiết lỗi
            "message": "Có lỗi xảy ra trong quá trình xử lý yêu cầu",
            "timestamp": datetime.now().isoformat(),
            "path": request.url.path,
        },
    )

# Đúng thì return , sai thì raise
@app.get("/promos/{code}", response_model=PromoPublic, status_code=status.HTTP_200_OK)
def get_promo(code: str):
    code_upper = code.upper()

    # Kiểm tra mã tồn tạ
    if code_upper not in promo_codes_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mã giảm giá không tồn tại",
        )

    # Lấy dữ liệu mã giảm giá từ database tạm
    promo = promo_codes_db[code_upper]

    # Kiểm tra trạng thái hoạt động
    if not promo["is_active"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mã giảm giá đã hết hạn sử dụng",
        )

    return promo