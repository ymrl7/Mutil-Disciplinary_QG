import httpx
import json
import re
from typing import Dict, Any, Optional
from config import settings


class LLMService:
    def __init__(self):
        self.api_key = settings.qwen_api_key
        self.api_url = settings.qwen_api_url
        self.model = settings.qwen_model
        self.max_review_iterations = 0
    
    async def generate_question(self, subject: str, difficulty: str = "中等", question_type: str = "选择题", knowledge_point: str = "", additional_description: str = "", count: int = 1, api_key: str = None) -> Dict[str, Any]:
        prompt = self._build_combined_prompt(subject, difficulty, question_type, knowledge_point, additional_description, count)
        generation_result = await self._call_qwen(prompt, api_key=api_key)
        
        if not generation_result["success"]:
            return generation_result
        
        try:
            result_data = json.loads(generation_result["data"])
            
            if isinstance(result_data, dict) and result_data.get("error"):
                return {
                    "success": False,
                    "error": f"请求不合理：{result_data.get('error', '')}",
                    "suggestion": result_data.get("suggestion", "")
                }
            
            if isinstance(result_data, dict) and "questions" in result_data:
                questions_data = result_data["questions"]
            elif isinstance(result_data, list):
                questions_data = result_data
            else:
                questions_data = [result_data]
            
            if not isinstance(questions_data, list):
                questions_data = [questions_data]
            
            current_content = json.dumps(questions_data, ensure_ascii=False)
            
            for i in range(self.max_review_iterations):
                review_result = await self.review_and_optimize(current_content, api_key=api_key)
                
                if not review_result["success"]:
                    break
                
                try:
                    review_data = json.loads(review_result["data"])
                    new_content = review_data.get("content", current_content)
                    if not isinstance(new_content, str):
                        new_content = json.dumps(new_content, ensure_ascii=False)
                    
                    if review_data.get("optimized", False):
                        current_content = new_content
                    else:
                        break
                except json.JSONDecodeError as e:
                    break
                except Exception as e:
                    break
            
            extracted_json = self._extract_json(current_content)
            if extracted_json:
                current_content = extracted_json
            
            try:
                questions_data = json.loads(current_content)
                if isinstance(questions_data, list):
                    for idx, q in enumerate(questions_data):
                        if not self._validate_question_type(q, question_type):
                            return {
                                "success": False,
                                "error": f"第{idx + 1}道题不符合{question_type}的格式要求，请重新生成"
                            }
            except json.JSONDecodeError:
                pass
            
            return {"success": True, "data": current_content}
            
        except json.JSONDecodeError as e:
            return {"success": False, "error": f"结果JSON解析失败：{str(e)}"}
        except Exception as e:
            return {"success": False, "error": f"结果处理异常：{str(e)}"}
    
    def _build_combined_prompt(self, subject: str, difficulty: str, question_type: str, knowledge_point: str = "", additional_description: str = "", count: int = 1) -> str:
        knowledge_point_text = f"，知识点：{knowledge_point}" if knowledge_point else ""
        additional_description_text = f"\n\n额外要求：{additional_description}" if additional_description else ""
        
        is_multiple_choice = question_type == "选择题"
        is_fill_blank = question_type == "填空题"
        is_short_answer = question_type == "简答题"
        is_calculation = question_type == "计算题"
        
        type_specific_requirements = ""
        if is_multiple_choice:
            type_specific_requirements = """- 每道题必须有4个选项（A、B、C、D）
- options字段必须是长度为4的数组
- answer字段应该标明正确选项（例如："A" 或 "B"）"""
        elif is_fill_blank:
            type_specific_requirements = """- 不要提供选项，options字段设为空数组[]
- 答案应该直接给出填空处的内容"""
        elif is_short_answer:
            type_specific_requirements = """- 不要提供选项，options字段设为空数组[]
- 应该是需要文字回答的问答题
- answer字段应该是完整的参考答案"""
        elif is_calculation:
            type_specific_requirements = """- 不要提供选项，options字段设为空数组[]
- 应该是需要计算过程的题目
- answer字段应该包含最终答案和计算过程"""
        
        return f"""请为{subject}学科生成{count}道{difficulty}难度的{question_type}{knowledge_point_text}。{additional_description_text}

【第一步：验证请求】
请先检查：
1. 知识点是否与学科匹配？（例如：语文题目不应包含数学知识点）
2. 额外要求是否与学科和知识点冲突？

如果发现问题，请直接返回JSON格式：
{{
  "error": "具体的错误原因",
  "suggestion": "修改建议（如果没有建议可以为空字符串）"
}}

【第二步：生成题目】
如果请求合理，请生成题目并返回JSON格式：
{{
  "questions": [
    {{
      "question": "题目内容（字符串）",
      "options": ["选项A", "选项B", "选项C", "选项D"],
      "answer": "正确答案（字符串）",
      "explanation": "解析说明（字符串）",
      "knowledge_point": "知识点（字符串，可选）"
    }}
  ]
}}

【重要：必须严格遵守以下要求】

1. 题型要求（必须严格遵守）：
{type_specific_requirements}

2. 内容要求：
- 问题内容要符合学科特点
- 难度适中，适合学生练习
- 每道题目都有多样性，内容不要重复

3. 输出格式要求（必须严格遵守）：
- 如果有问题，返回包含 error 和 suggestion 的JSON
- 如果没问题，返回包含 questions 数组的JSON

4. 【绝对禁止】：
- 绝对不要生成与要求题型不符的题目
- 如果要求生成简答题，绝对不要生成选择题
- 如果要求生成填空题，绝对不要生成简答题
- 绝对不要在非选择题中添加options选项

5. 重要：必须只返回JSON格式，不要包含任何其他文字说明、Markdown格式或代码块

请直接返回JSON格式，不要包含其他文字说明。"""
    
    async def review_and_optimize(self, content: str, api_key: str = None) -> Dict[str, Any]:
        if not isinstance(content, str):
            content = json.dumps(content, ensure_ascii=False)
        prompt = self._build_review_prompt(content)
        return await self._call_qwen(prompt, api_key=api_key)
    
    def _build_review_prompt(self, content: str) -> str:
        return f"""请审查以下题目内容，检查是否存在以下问题：
1. 内容是否准确、无错误？
2. 内容是否冗余、啰嗦？
3. 题目表述是否清晰易懂？
4. 答案和解析是否正确？
5. 知识点是否与题目匹配？

待审查的题目内容：
{content}

请根据审查结果：
- 如果内容已经完美（准确、无冗余、清晰），直接返回原始内容
- 如果发现问题，请修改后返回优化后的版本

输出格式为JSON，包含以下字段：
- optimized: 布尔值，表示是否进行了优化
- content: 优化后的内容（如果没有优化，则返回原始内容）
- issues_found: 字符串数组，列出发现的问题（如果没有问题，返回空数组）
- improvements: 字符串数组，列出所做的改进（如果没有改进，返回空数组）

重要：必须只返回JSON格式，不要包含任何其他文字说明、Markdown格式或代码块

请直接返回JSON格式，不要包含其他文字说明。"""
    
    async def edit_question(self, question: str, requirement: str, api_key: str = None) -> Dict[str, Any]:
        prompt = self._build_edit_prompt(question, requirement)
        edit_result = await self._call_qwen(prompt, api_key=api_key)
        
        if not edit_result["success"]:
            return edit_result
        
        current_content = edit_result["data"]
        if not isinstance(current_content, str):
            current_content = json.dumps(current_content, ensure_ascii=False)
        
        for i in range(self.max_review_iterations):
            review_result = await self.review_and_optimize(current_content, api_key=api_key)
            
            if not review_result["success"]:
                break
            
            try:
                review_data = json.loads(review_result["data"])
                new_content = review_data.get("content", current_content)
                if not isinstance(new_content, str):
                    new_content = json.dumps(new_content, ensure_ascii=False)
                
                if review_data.get("optimized", False):
                    current_content = new_content
                else:
                    break
            except json.JSONDecodeError as e:
                break
            except Exception as e:
                break
        
        extracted_json = self._extract_json(current_content)
        if extracted_json:
            current_content = extracted_json
        
        return {"success": True, "data": current_content}
    
    def _build_edit_prompt(self, question: str, requirement: str) -> str:
        return f"""请根据以下修改需求修改题目：

原始题目：
{question}

修改需求：
{requirement}

要求：
1. 请根据修改需求对题目进行修改
2. 保持题目的学科特点和难度水平
3. 支持题型变换（如：选择题→填空题、填空题→选择题等）
4. 支持知识点变换（如：将知识点从"一元一次方程"改为"二元一次方程"等）
5. 如果是选择题，请提供4个选项，并标注正确答案
6. 如果是填空题或简答题，请提供参考答案
7. 输出格式为JSON，包含以下字段：
   - question: 修改后的题目内容
   - options: 选项列表（仅选择题需要）
   - answer: 正确答案
   - explanation: 解析说明

重要：必须只返回JSON格式，不要包含任何其他文字说明、Markdown格式或代码块

请直接返回JSON格式，不要包含其他文字说明。"""
    
    async def _call_qwen(self, prompt: str, api_key: str = None) -> Dict[str, Any]:
        use_api_key = api_key if api_key else self.api_key
        headers = {
            "Authorization": f"Bearer {use_api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "input": {
                "messages": [
                    {"role": "user", "content": prompt}
                ]
            },
            "parameters": {
                "result_format": "message",
                "temperature": 0.7
            }
        }
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(self.api_url, headers=headers, json=payload, timeout=120.0)
                response.raise_for_status()
                result = response.json()
                
                content = result["output"]["choices"][0]["message"]["content"]
                if not isinstance(content, str):
                    content = json.dumps(content, ensure_ascii=False)
                return {"success": True, "data": content}
        except httpx.HTTPStatusError as e:
            return {"success": False, "error": f"API请求失败（状态码：{e.response.status_code}）：{str(e)}"}
        except (KeyError, IndexError) as e:
            return {"success": False, "error": f"API响应结构异常：{str(e)}"}
        except Exception as e:
            return {"success": False, "error": f"请求过程异常：{str(e)}"}
    
    def _extract_json(self, text: Any) -> Optional[str]:
        if not isinstance(text, str):
            if isinstance(text, (dict, list)):
                return json.dumps(text, ensure_ascii=False)
            return None
        
        text = text.strip()
        
        json_match = re.search(r'```json\s*([\s\S]*?)\s*```', text)
        if json_match:
            return json_match.group(1).strip()
        
        json_match = re.search(r'```\s*([\s\S]*?)\s*```', text)
        if json_match:
            return json_match.group(1).strip()
        
        brace_start = text.find('{')
        bracket_start = text.find('[')
        
        if brace_start == -1 and bracket_start == -1:
            return None
        
        if brace_start != -1 and (bracket_start == -1 or brace_start < bracket_start):
            start = brace_start
            count = 1
            i = start + 1
            while i < len(text) and count > 0:
                if text[i] == '{':
                    count += 1
                elif text[i] == '}':
                    count -= 1
                i += 1
            return text[start:i]
        else:
            start = bracket_start
            count = 1
            i = start + 1
            while i < len(text) and count > 0:
                if text[i] == '[':
                    count += 1
                elif text[i] == ']':
                    count -= 1
                i += 1
            return text[start:i]
    
    def _validate_question_type(self, question: Dict, expected_type: str) -> bool:
        """验证题目是否符合指定题型的要求"""
        options = question.get("options", [])
        
        if expected_type == "选择题":
            return len(options) == 4
        else:
            return len(options) == 0


llm_service = LLMService()