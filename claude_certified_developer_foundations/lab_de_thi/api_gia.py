"""Messages API giả: không gọi mạng, không tốn tiền, nhưng BẮT LỖI như API thật.

Nó kiểm tra các luật hay bị hỏi trong đề rồi trả câu trả lời theo kịch bản viết sẵn.
Đây là bản rút gọn để học. Request qua được đây chưa chắc qua được API thật.

    api = ApiGia([tra_loi(chu("Xin chào"))])
    r = api.messages.create(model=OPUS, max_tokens=2000, messages=[...])
    api.da_nhan[0]["messages"]      # xem model thực sự nhận được gì
"""
import copy

OPUS, SONNET, HAIKU, HAIKU_CU = "claude-opus-5-6", "claude-sonnet-5-6", "claude-haiku-5-5", "claude-haiku-4-5"
MODEL_MOI = {OPUS, SONNET, HAIKU}
KHONG_EP_TOOL = {OPUS, SONNET}


class LoiApi(Exception):
    """Giống anthropic.APIStatusError: có status_code, type, request_id, headers."""

    def __init__(self, status_code, type, message, headers=None, details=None):
        super().__init__(f"{status_code} {type}: {message}")
        self.status_code, self.type, self.message = status_code, type, message
        self.headers, self.details = headers or {}, details or {}
        self.request_id = "req_gia_001"


class Khoi(dict):
    """Khối nội dung: đọc được cả khoi["type"] lẫn khoi.type."""
    __getattr__ = dict.get


def chu(text):
    return Khoi(type="text", text=text)


def nghi(thinking="", signature="chu-ky-gia"):
    return Khoi(type="thinking", thinking=thinking, signature=signature)


def goi_tool(id, name, input):
    return Khoi(type="tool_use", id=id, name=name, input=input)


def tra_loi(*content, stop_reason=None, **usage):
    """Tạo response. Không ghi stop_reason thì suy từ content."""
    if stop_reason is None:
        stop_reason = "tool_use" if any(k["type"] == "tool_use" for k in content) else "end_turn"
    return Khoi(role="assistant", content=list(content), stop_reason=stop_reason,
                usage=Khoi(input_tokens=usage.get("input_tokens", 100),
                           output_tokens=usage.get("output_tokens", 50),
                           cache_creation_input_tokens=usage.get("cache_creation_input_tokens", 0),
                           cache_read_input_tokens=usage.get("cache_read_input_tokens", 0)),
                _request_id="req_gia_001")


def _400(msg):
    raise LoiApi(400, "invalid_request_error", msg)


def _khoi(content):
    return [{"type": "text", "text": content}] if isinstance(content, str) else list(content)


def kiem_tra_request(kw):
    """Ném LoiApi 400 nếu request phạm luật."""
    model = kw.get("model") or _400("model: Field required")
    if not isinstance(kw.get("max_tokens"), int) or kw["max_tokens"] < 1:
        _400("max_tokens: Field required")
    for t in ("temperature", "top_p", "top_k"):
        if t in kw:
            _400(f"{t}: không còn được nhận")

    thinking = kw.get("thinking") or {}
    effort = (kw.get("output_config") or {}).get("effort")
    if model == HAIKU_CU:
        if thinking.get("type") == "adaptive":
            _400("thinking: model này chỉ nhận type 'enabled' kèm budget_tokens")
        if effort:
            _400("output_config.effort: model này không hỗ trợ")
        if thinking.get("type") == "enabled" and not 1024 <= thinking.get("budget_tokens", 0) < kw["max_tokens"]:
            _400("thinking.budget_tokens: phải từ 1024 và nhỏ hơn max_tokens")
    elif model in MODEL_MOI and (thinking.get("type") == "enabled" or "budget_tokens" in thinking):
        _400("thinking: budget_tokens không còn được nhận, dùng type 'adaptive'")
    if effort not in (None, "low", "medium", "high", "xhigh", "max"):
        _400(f"output_config.effort: không có mức {effort!r}")
    if model in KHONG_EP_TOOL and (kw.get("tool_choice") or {}).get("type") in ("any", "tool"):
        _400("tool_choice: model này không cho ép gọi tool")

    messages = kw.get("messages") or _400("messages: Field required")
    for i, m in enumerate(messages):
        if m["role"] not in ("user", "assistant", "system"):
            _400(f"messages.{i}.role: không có role {m['role']!r}")
        if m["role"] == "system" and (i == 0 or messages[i - 1]["role"] != "user"):
            _400(f"messages.{i}: message system phải đứng ngay sau lượt user")
        khoi = _khoi(m["content"])
        loai = [k["type"] for k in khoi]
        truoc = _khoi(messages[i - 1]["content"]) if i and messages[i - 1]["role"] == "assistant" else []
        cho = [k["id"] for k in truoc if k["type"] == "tool_use"]
        co = [k["tool_use_id"] for k in khoi if k["type"] == "tool_result"]
        thieu, thua = set(cho) - set(co), set(co) - set(cho)
        if thieu:
            _400(f"messages.{i}: tool_use {sorted(thieu)} không có tool_result ở message ngay sau")
        if thua:
            _400(f"messages.{i}: tool_result {sorted(thua)} không khớp tool_use nào ở message ngay trước")
        if co and m["role"] != "user":
            _400(f"messages.{i}: tool_result phải nằm trong message user")
        if co and loai[:len(co)] != ["tool_result"] * len(co):
            _400(f"messages.{i}: mọi tool_result phải đứng trước chữ")
    cuoi = messages[-1]
    if cuoi["role"] == "assistant":
        loai = {k["type"] for k in _khoi(cuoi["content"])}
        if "tool_use" in loai:
            _400("messages: tool_use cuối chưa có tool_result")
        if "server_tool_use" not in loai:       # pause_turn được phép gửi lại nguyên content
            _400("messages: model này không nhận prefill, message cuối phải là user")


class ApiGia:
    """kich_ban: danh sách response (hoặc lỗi) trả lần lượt, hoặc hàm nhận request và trả response."""

    def __init__(self, kich_ban, *, toi_da=20):
        self._kich_ban, self._toi_da = kich_ban, toi_da
        self.da_nhan = []
        self.messages = self

    def create(self, **kw):
        self.da_nhan.append(copy.deepcopy(kw))
        if len(self.da_nhan) > self._toi_da:
            raise AssertionError(f"đã gọi API quá {self._toi_da} lần, vòng lặp không dừng")
        kiem_tra_request(kw)
        if callable(self._kich_ban):
            r = self._kich_ban(self.da_nhan[-1])
        elif len(self.da_nhan) > len(self._kich_ban):
            raise AssertionError(f"gọi API lần thứ {len(self.da_nhan)}, nhiều hơn mức cần thiết")
        else:
            r = self._kich_ban[len(self.da_nhan) - 1]
        if isinstance(r, Exception):
            raise r
        return copy.deepcopy(r)
