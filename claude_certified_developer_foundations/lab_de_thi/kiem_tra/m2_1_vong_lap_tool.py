from api_gia import OPUS, ApiGia, Khoi, chu, goi_tool, nghi, tra_loi
from khung import BoCa, bang, dung, phai_loi

ca = BoCa("Vòng lặp tool")
LOOP = "02_applications_integration.md#vòng-lặp-tool-bốn-luật-hay-sai"
TOOLS = [{"name": "ton_kho", "description": "Số hộp còn lại", "input_schema": {"type": "object"}}]


def kho(da_chay=None):
    def ton_kho(i):
        if da_chay is not None:
            da_chay.append(i)
        if i.get("cn") == "Huế":
            raise TimeoutError("kho Huế không phản hồi sau 10 giây")
        return "12 hộp"
    return {"ton_kho": ton_kho}


def chay(b, kich_ban, kho_tool=None, **kw):
    api = ApiGia(kich_ban)
    return api, b.tro_ly(api, OPUS, "Còn Panadol không?", TOOLS, kho_tool or kho(), **kw)


@ca("Không có tool thì trả về câu trả lời", doc=LOOP, giu=True)
def _(b):
    bang(chay(b, [tra_loi(chu("Chào bạn"))])[1], "Chào bạn")


@ca("Claude nói \"Để tôi kiểm tra\" rồi gọi tool: phải chạy tool, chưa phải là xong", doc=LOOP)
def _(b):
    _, chu_cuoi = chay(b, [tra_loi(chu("Để tôi kiểm tra..."), goi_tool("t1", "ton_kho", {"cn": "Hà Nội"})),
                           tra_loi(chu("Còn 12 hộp"))])
    bang(chu_cuoi, "Còn 12 hộp", "Dựa vào stop_reason, đừng dựa vào việc có chữ hay không")


@ca("Câu trả lời đứng sau khối thinking vẫn đọc được",
    doc="05_model_selection_optimization.md#đọc-response-có-thinking")
def _(b):
    bang(chay(b, [tra_loi(nghi(), chu("Còn hàng"))])[1], "Còn hàng", "Chọn khối theo type, không theo vị trí")


@ca("Hai tool trong một lượt: trả đủ hai kết quả trong một message", doc=LOOP)
def _(b):
    api, _ = chay(b, [tra_loi(goi_tool("t1", "ton_kho", {"cn": "Hà Nội"}), goi_tool("t2", "ton_kho", {"cn": "Vinh"})),
                      tra_loi(chu("xong"))])
    ket = api.da_nhan[1]["messages"][-1]
    bang([k["tool_use_id"] for k in ket["content"]], ["t1", "t2"])


@ca("Một tool bị timeout: Claude nhận is_error kèm lý do, tool còn lại vẫn có kết quả", doc=LOOP)
def _(b):
    api, _ = chay(b, [tra_loi(goi_tool("t1", "ton_kho", {"cn": "Huế"}), goi_tool("t2", "ton_kho", {"cn": "Vinh"})),
                      tra_loi(chu("Kho Huế đang lỗi"))])
    hong, tot = api.da_nhan[1]["messages"][-1]["content"]
    bang(hong.get("is_error"), True)
    dung("Huế" in str(hong["content"]), "Nói rõ cái gì hỏng để Claude báo lại hoặc thử cách khác")
    dung(not tot.get("is_error"), "Tool chạy tốt thì không được đánh dấu lỗi")


@ca("server_tool_use do Anthropic chạy: không chạy hộ, không trả tool_result",
    doc="02_applications_integration.md#gọi-server-tool-và-client-tool-trong-cùng-một-lượt")
def _(b):
    may_chu = [Khoi(type="server_tool_use", id="srv1", name="web_search", input={"query": "panadol"}),
               Khoi(type="web_search_tool_result", tool_use_id="srv1", content=[])]
    api, _ = chay(b, [tra_loi(*may_chu, goi_tool("t1", "ton_kho", {"cn": "Vinh"})), tra_loi(chu("xong"))])
    bang([k["tool_use_id"] for k in api.da_nhan[1]["messages"][-1]["content"]], ["t1"])


@ca("Bị cắt vì max_tokens: không chạy tool dở, gọi lại với trần cao hơn",
    doc="02_applications_integration.md#tool_use-bị-cắt-ngang-đừng-chạy")
def _(b):
    da_chay = []
    api, _ = chay(b, [tra_loi(goi_tool("t1", "ton_kho", {}), stop_reason="max_tokens"), tra_loi(chu("Còn 12 hộp"))],
                  kho(da_chay))
    bang(da_chay, [], "Input của tool này đã bị cắt cụt")
    dung(api.da_nhan[1]["max_tokens"] > api.da_nhan[0]["max_tokens"], "Trần cũ thì lần sau lại bị cắt")
    bang(len(api.da_nhan[1]["messages"]), 1, "Bỏ hẳn response cụt, đừng gửi nó đi")


@ca("pause_turn: gửi lại nguyên content để chạy tiếp, không thêm lượt user",
    doc="02_applications_integration.md#bảng-stop_reason-đầy-đủ")
def _(b):
    dang_do = Khoi(type="server_tool_use", id="srv1", name="web_search", input={"query": "x"})
    api, chu_cuoi = chay(b, [tra_loi(dang_do, stop_reason="pause_turn"), tra_loi(chu("Tìm xong"))])
    bang(api.da_nhan[1]["messages"][-1], {"role": "assistant", "content": [dang_do]})
    bang(chu_cuoi, "Tìm xong")


@ca("Claude gọi tool mãi không thôi: dừng sau toi_da_luot lượt và báo lỗi",
    doc="01_agents_workflows.md#4-vòng-lặp-đúng")
def _(b):
    api = ApiGia(lambda kw: tra_loi(goi_tool(f"t{len(kw['messages'])}", "ton_kho", {"cn": "Vinh"})))
    phai_loi(RuntimeError, b.tro_ly, api, OPUS, "x", TOOLS, kho(), toi_da_luot=3,
             goi_y="Hết lượt mà vẫn trả về như bình thường thì người dùng tưởng là xong")
    bang(len(api.da_nhan), 3)
