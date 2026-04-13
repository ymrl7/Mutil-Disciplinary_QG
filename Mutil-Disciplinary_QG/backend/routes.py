from fastapi import APIRouter, HTTPException, Depends, Header
from pydantic import BaseModel
from typing import Optional, List
from llm_service import llm_service
from database import db
import json
from auth import (
    get_password_hash, verify_password, create_access_token,
    get_current_user, validate_phone
)
from datetime import timedelta
from config import settings
from email_service import email_service


class QuestionRequest(BaseModel):
    subject: str
    difficulty: Optional[str] = "中等"
    question_type: Optional[str] = "选择题"
    knowledge_point: str
    additional_description: Optional[str] = ""
    count: Optional[int] = 1


class EditQuestionRequest(BaseModel):
    question: str
    requirement: str
    subject: Optional[str] = "修改题目"
    difficulty: Optional[str] = "中等"
    question_type: Optional[str] = "修改题目"
    knowledge_point: Optional[str] = "修改题目"


class QuestionResponse(BaseModel):
    success: bool
    data: Optional[str] = None
    error: Optional[str] = None
    suggestion: Optional[str] = None


class RegisterRequest(BaseModel):
    phone: str
    email: str
    password: str
    confirm_password: str
    verification_code: str


class LoginRequest(BaseModel):
    phone: str
    password: str


class SendCodeRequest(BaseModel):
    email: str
    type: str


class ResetPasswordRequest(BaseModel):
    email: str
    new_password: str
    confirm_password: str
    verification_code: str


class VerifyCodeRequest(BaseModel):
    email: str
    verification_code: str
    type: str


class ApiKeyRequest(BaseModel):
    api_key: str


class ApiKeyResponse(BaseModel):
    success: bool
    has_api_key: Optional[bool] = None
    message: Optional[str] = None
    error: Optional[str] = None


class AuthResponse(BaseModel):
    success: bool
    access_token: Optional[str] = None
    token_type: str = "bearer"
    message: Optional[str] = None
    error: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None


router = APIRouter(prefix="/api", tags=["api"])


async def get_token_from_header(authorization: Optional[str] = Header(None)) -> Optional[str]:
    if authorization and authorization.startswith("Bearer "):
        return authorization[7:]
    return None


async def get_current_user_dependency(token: Optional[str] = Depends(get_token_from_header)):
    if token:
        user = get_current_user(token)
        if user:
            return user
    raise HTTPException(status_code=401, detail="未认证或认证已过期")


@router.get("/api-key", response_model=ApiKeyResponse)
async def get_api_key_status(current_user: dict = Depends(get_current_user_dependency)):
    api_key = db.get_api_key(current_user["id"])
    has_api_key = api_key is not None and api_key.strip() != ""
    return ApiKeyResponse(
        success=True,
        has_api_key=has_api_key
    )


@router.post("/api-key", response_model=ApiKeyResponse)
async def save_api_key(
    request: ApiKeyRequest,
    current_user: dict = Depends(get_current_user_dependency)
):
    if not request.api_key or request.api_key.strip() == "":
        return ApiKeyResponse(
            success=False,
            error="API Key 不能为空"
        )
    
    success = db.update_api_key(current_user["id"], request.api_key.strip())
    if success:
        return ApiKeyResponse(
            success=True,
            message="API Key 保存成功"
        )
    else:
        return ApiKeyResponse(
            success=False,
            error="保存失败，请重试"
        )


@router.post("/auth/send-code", response_model=AuthResponse)
async def send_code(request: SendCodeRequest):
    if not request.email or '@' not in request.email:
        return AuthResponse(
            success=False, error="请输入有效的邮箱地址")
    
    if request.type not in ["注册", "找回密码"]:
        return AuthResponse(
            success=False, error="验证码类型无效")
    
    code = email_service.generate_code()
    success = email_service.send_verification_code(request.email, code, request.type)
    
    if success:
        db.save_verification_code(request.email, code, request.type)
        return AuthResponse(
            success=True,
            message=f"验证码已发送到 {request.email}"
        )
    else:
        return AuthResponse(
            success=False, error="发送验证码失败，请重试")


@router.post("/auth/register", response_model=AuthResponse)
async def register(request: RegisterRequest):
    if not validate_phone(request.phone):
        return AuthResponse(
            success=False, error="请输入有效的11位手机号码")
    
    if not request.email or '@' not in request.email:
        return AuthResponse(
            success=False, error="请输入有效的邮箱地址")
    
    if len(request.password) < 6:
        return AuthResponse(
            success=False, error="密码长度至少6位")
    
    if request.password != request.confirm_password:
        return AuthResponse(
            success=False, error="两次输入的密码不一致")
    
    if not request.verification_code:
        return AuthResponse(
            success=False, error="请输入验证码")
    
    if not db.verify_code(request.email, request.verification_code, "注册"):
        return AuthResponse(
            success=False, error="验证码无效或已过期")
    
    existing_user = db.get_user_by_phone(request.phone)
    if existing_user:
        return AuthResponse(
            success=False, error="该手机号已注册")
    
    existing_email = db.get_user_by_email(request.email)
    if existing_email:
        return AuthResponse(
            success=False, error="该邮箱已注册")
    
    hashed_password = get_password_hash(request.password)
    user_id = db.create_user(request.phone, request.email, hashed_password)
    
    if user_id:
        access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
        access_token = create_access_token(
            data={"sub": str(user_id)}, expires_delta=access_token_expires
        )
        return AuthResponse(
            success=True,
            access_token=access_token,
            message="注册成功",
            email=request.email,
            phone=request.phone
        )
    else:
        return AuthResponse(
            success=False, error="注册失败，请重试")


@router.post("/auth/login", response_model=AuthResponse)
async def login(request: LoginRequest):
    user = db.get_user_by_phone(request.phone)
    if not user:
        return AuthResponse(
            success=False, error="用户不存在")
    
    if not verify_password(request.password, user["password"]):
        return AuthResponse(
            success=False, error="密码错误")
    
    access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
    access_token = create_access_token(
        data={"sub": str(user["id"])}, expires_delta=access_token_expires
    )
    
    return AuthResponse(
        success=True,
        access_token=access_token,
        message="登录成功",
        email=user["email"],
        phone=user["phone"]
    )


@router.post("/auth/verify-code", response_model=AuthResponse)
async def verify_code(request: VerifyCodeRequest):
    if not request.email or '@' not in request.email:
        return AuthResponse(
            success=False, error="请输入有效的邮箱地址")
    
    if not request.verification_code:
        return AuthResponse(
            success=False, error="请输入验证码")
    
    if not db.verify_code(request.email, request.verification_code, request.type):
        return AuthResponse(
            success=False, error="验证码无效或已过期")
    
    return AuthResponse(
        success=True,
        message="验证码验证成功"
    )


@router.post("/auth/reset-password", response_model=AuthResponse)
async def reset_password(request: ResetPasswordRequest):
    if not request.email or '@' not in request.email:
        return AuthResponse(
            success=False, error="请输入有效的邮箱地址")
    
    if len(request.new_password) < 6:
        return AuthResponse(
            success=False, error="密码长度至少6位")
    
    if request.new_password != request.confirm_password:
        return AuthResponse(
            success=False, error="两次输入的密码不一致")
    
    if not request.verification_code:
        return AuthResponse(
            success=False, error="请输入验证码")
    
    if not db.verify_code(request.email, request.verification_code, "找回密码"):
        return AuthResponse(
            success=False, error="验证码无效或已过期")
    
    user = db.get_user_by_email(request.email)
    if not user:
        return AuthResponse(
            success=False, error="该邮箱未注册")
    
    hashed_password = get_password_hash(request.new_password)
    success = db.update_password(user["id"], hashed_password)
    
    if success:
        return AuthResponse(
            success=True,
            message="密码重置成功"
        )
    else:
        return AuthResponse(
            success=False, error="密码重置失败，请重试")


@router.post("/generate-question", response_model=QuestionResponse)
async def generate_question(
    request: QuestionRequest,
    current_user: dict = Depends(get_current_user_dependency)
):
    try:
        user_api_key = db.get_api_key(current_user["id"])
        
        if not user_api_key or user_api_key.strip() == "":
            return QuestionResponse(
                success=False,
                error="请先设置您的 API Key"
            )
        
        result = await llm_service.generate_question(
            subject=request.subject,
            difficulty=request.difficulty,
            question_type=request.question_type,
            knowledge_point=request.knowledge_point,
            additional_description=request.additional_description,
            count=request.count,
            api_key=user_api_key
        )
        
        if result["success"]:
            try:
                questions_data = json.loads(result["data"])
                if isinstance(questions_data, list):
                    for question_data in questions_data:
                        db.save_question(
                            subject=request.subject,
                            difficulty=request.difficulty,
                            question_type=request.question_type,
                            knowledge_point=request.knowledge_point,
                            additional_description=request.additional_description,
                            question_data=question_data,
                            user_id=current_user["id"]
                        )
                else:
                    question_data = questions_data
                    db.save_question(
                        subject=request.subject,
                        difficulty=request.difficulty,
                        question_type=request.question_type,
                        knowledge_point=request.knowledge_point,
                        additional_description=request.additional_description,
                        question_data=question_data,
                        user_id=current_user["id"]
                    )
            except json.JSONDecodeError:
                pass
        
        return QuestionResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成问题失败: {str(e)}")


@router.get("/subjects")
async def get_subjects():
    subjects = [
        {"name": "数学", "value": "数学"},
        {"name": "语文", "value": "语文"},
        {"name": "英语", "value": "英语"},
        {"name": "物理", "value": "物理"},
        {"name": "化学", "value": "化学"},
        {"name": "生物", "value": "生物"},
        {"name": "历史", "value": "历史"},
        {"name": "地理", "value": "地理"},
        {"name": "政治", "value": "政治"}
    ]
    return {"success": True, "data": subjects}


@router.get("/difficulties")
async def get_difficulties():
    difficulties = [
        {"name": "简单", "value": "简单"},
        {"name": "中等", "value": "中等"},
        {"name": "困难", "value": "困难"}
    ]
    return {"success": True, "data": difficulties}


@router.get("/question-types")
async def get_question_types(subject: Optional[str] = None):
    question_types_by_subject = {
        "数学": [
            {"name": "选择题", "value": "选择题"},
            {"name": "填空题", "value": "填空题"},
            {"name": "简答题", "value": "简答题"},
            {"name": "计算题", "value": "计算题"}
        ],
        "物理": [
            {"name": "选择题", "value": "选择题"},
            {"name": "填空题", "value": "填空题"},
            {"name": "简答题", "value": "简答题"},
            {"name": "计算题", "value": "计算题"}
        ],
        "化学": [
            {"name": "选择题", "value": "选择题"},
            {"name": "填空题", "value": "填空题"},
            {"name": "简答题", "value": "简答题"},
            {"name": "计算题", "value": "计算题"}
        ],
        "生物": [
            {"name": "选择题", "value": "选择题"},
            {"name": "填空题", "value": "填空题"},
            {"name": "简答题", "value": "简答题"}
        ],
        "语文": [
            {"name": "选择题", "value": "选择题"},
            {"name": "填空题", "value": "填空题"},
            {"name": "简答题", "value": "简答题"}
        ],
        "英语": [
            {"name": "选择题", "value": "选择题"},
            {"name": "填空题", "value": "填空题"},
            {"name": "简答题", "value": "简答题"}
        ],
        "历史": [
            {"name": "选择题", "value": "选择题"},
            {"name": "填空题", "value": "填空题"},
            {"name": "简答题", "value": "简答题"}
        ],
        "地理": [
            {"name": "选择题", "value": "选择题"},
            {"name": "填空题", "value": "填空题"},
            {"name": "简答题", "value": "简答题"}
        ],
        "政治": [
            {"name": "选择题", "value": "选择题"},
            {"name": "填空题", "value": "填空题"},
            {"name": "简答题", "value": "简答题"}
        ]
    }
    
    if subject and subject in question_types_by_subject:
        question_types = question_types_by_subject[subject]
    else:
        question_types = [
            {"name": "选择题", "value": "选择题"},
            {"name": "填空题", "value": "填空题"},
            {"name": "简答题", "value": "简答题"},
            {"name": "计算题", "value": "计算题"}
        ]
    
    return {"success": True, "data": question_types}


@router.get("/history")
async def get_history(
    subject: Optional[str] = None, 
    difficulty: Optional[str] = None,
    question_type: Optional[str] = None,
    knowledge_point: Optional[str] = None,
    limit: int = 50,
    current_user: dict = Depends(get_current_user_dependency)
):
    try:
        questions = db.get_questions(
            user_id=current_user["id"],
            subject=subject,
            difficulty=difficulty,
            question_type=question_type,
            knowledge_point=knowledge_point,
            limit=limit
        )
        return {"success": True, "data": questions}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取历史记录失败: {str(e)}")


@router.get("/history/{question_id}")
async def get_question_by_id(
    question_id: int,
    current_user: dict = Depends(get_current_user_dependency)
):
    try:
        question = db.get_question_by_id(question_id)
        if question:
            if question.get("user_id") is None or question["user_id"] == current_user["id"]:
                return {"success": True, "data": question}
            else:
                raise HTTPException(status_code=403, detail="无权访问该问题")
        else:
            raise HTTPException(status_code=404, detail="问题不存在")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取问题失败: {str(e)}")


@router.delete("/history/{question_id}")
async def delete_question(
    question_id: int,
    current_user: dict = Depends(get_current_user_dependency)
):
    try:
        question = db.get_question_by_id(question_id)
        if not question:
            raise HTTPException(status_code=404, detail="问题不存在")
        
        if question.get("user_id") is not None and question["user_id"] != current_user["id"]:
            raise HTTPException(status_code=403, detail="无权删除该问题")
        
        success = db.delete_question(question_id)
        if success:
            return {"success": True, "message": "删除成功"}
        else:
            raise HTTPException(status_code=404, detail="问题不存在")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除问题失败: {str(e)}")


@router.get("/statistics")
async def get_statistics():
    try:
        stats = db.get_statistics()
        return {"success": True, "data": stats}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取统计信息失败: {str(e)}")


@router.post("/edit-question", response_model=QuestionResponse)
async def edit_question(
    request: EditQuestionRequest,
    current_user: dict = Depends(get_current_user_dependency)
):
    try:
        user_api_key = db.get_api_key(current_user["id"])
        
        if not user_api_key or user_api_key.strip() == "":
            return QuestionResponse(
                success=False,
                error="请先设置您的 API Key"
            )
        
        result = await llm_service.edit_question(
            question=request.question,
            requirement=request.requirement,
            api_key=user_api_key
        )
        
        if result["success"]:
            try:
                question_data = json.loads(result["data"])
                db.save_question(
                    subject=request.subject,
                    difficulty=request.difficulty,
                    question_type=request.question_type,
                    knowledge_point=request.knowledge_point,
                    additional_description=request.requirement,
                    question_data=question_data,
                    user_id=current_user["id"]
                )
            except json.JSONDecodeError:
                pass
        
        return QuestionResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"修改问题失败: {str(e)}")
