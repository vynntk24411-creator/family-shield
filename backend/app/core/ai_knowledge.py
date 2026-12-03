"""Deterministic guidance for synthetic demo; sources reviewed separately by team."""
import re
RULES = {
 'KB01': {'text':'Không chia sẻ mã OTP hoặc mật khẩu. Xác minh yêu cầu bằng ứng dụng hoặc kênh chính thức do bạn tự mở.', 'source_id':'SRC09','url':'https://www.momo.vn/hoi-dap/nhan-biet-dau-hieu-lua-dao-nhu-the-nao'},
 'KB02': {'text':'Nếu nghi giao dịch MoMo bất thường hoặc mất tiền, mở ứng dụng MoMo và dùng chức năng phản ánh giao dịch rủi ro.', 'source_id':'SRC10','url':'https://www.momo.vn/hoi-dap/toi-bi-mat-tien-trong-tai-khoan-momo'},
 'KB03': {'text':'Nếu cần hỗ trợ về MoMo, tự mở mục Trợ giúp trong ứng dụng để gửi yêu cầu và theo dõi kết quả.', 'source_id':'SRC-V2-04','url':'https://www.momo.vn/huong-dan/huong-dan-gui-yeu-cau-ho-tro-bang-tinh-nang-tro-giup'}
}

GENERAL_RULES = {
 'KB04': {'text':'Tạm dừng chuyển tiền nếu chưa xác minh người nhận hoặc yêu cầu thanh toán. Đối chiếu qua kênh chính thức do bạn tự mở.', 'source_id':'SRC01','url':'https://mps.gov.vn/bai-viet/nang-cao-canh-giac-truoc-25-kich-ban-lua-dao-tren-khong-gian-mang-nam-2026-1788865614'},
 'KB05': {'text':'Nếu cuộc gọi tự xưng cơ quan chức năng yêu cầu chuyển tiền, ngắt liên lạc và chủ động xác minh trực tiếp với cơ quan Công an gần nhất.', 'source_id':'SRC-GENERAL-02','url':'https://mps.gov.vn/bai-viet/cong-an-phuong-kip-thoi-ngan-chan-vu-lua-dao-chuyen-200-trieu-dong-1794369614'},
 'KB06': {'text':'Nếu nghi đã chuyển tiền hoặc cung cấp thông tin xác thực cho đối tượng lừa đảo, liên hệ ngân hàng qua kênh chính thức để được hỗ trợ bảo vệ tài khoản và trình báo cơ quan Công an.', 'source_id':'SRC-GENERAL-03','url':'https://mps.gov.vn/bai-viet/canh-bao-thu-doan-gia-danh-co-quan-cong-an-gui-tin-nhan-phat-nguoi-kem-duong-link-gia-mao-de-lua-dao-chiem-doat-tai-san-1788945012'}
}

RELEASE_RULES = {
 'KB07': {'text':'Nếu người quen nhắn vay tiền, hãy tự gọi số đã lưu hoặc gặp trực tiếp để xác minh trước khi chuyển thêm.', 'source_id':'SRC-RELEASE-01','url':'https://mps.gov.vn/bai-viet/phu-tho-canh-giac-thu-doan-dung-kich-ban-mao-danh-zalo-nguoi-quen-de-lua-dao-1788481818'},
 'KB08': {'text':'Nếu chuyển nhầm tiền, lưu chứng từ và liên hệ ngân hàng qua kênh chính thức để tra soát. Không chuyển thêm phí theo yêu cầu của người lạ.', 'source_id':'SRC-RELEASE-02','url':'https://www.mps.gov.vn/bai-viet/canh-giac-thu-doan-lua-dao-va-quy-trinh-xu-ly-an-toan-khi-chuyen-nham-tien-qua-tai-khoan-1770361075'},
 'KB09': {'text':'Không xác nhận giao dịch chỉ dựa vào ảnh chụp hoặc tin nhắn. Hãy đối chiếu thông tin với người liên quan qua kênh chính thức trước khi chuyển tiền.', 'source_id':'SRC-RELEASE-01','url':'https://mps.gov.vn/bai-viet/phu-tho-canh-giac-thu-doan-dung-kich-ban-mao-danh-zalo-nguoi-quen-de-lua-dao-1788481818'},
 'KB10': {'text':'Nếu giao dịch qua MoMo cần kiểm tra lại, tự mở chi tiết giao dịch và gửi yêu cầu trợ giúp để được hỗ trợ.', 'source_id':'SRC-RELEASE-03','url':'https://www.momo.vn/hoi-dap/khi-chuyen-tien-neu-gap-su-co-va-nguoi-nhan-khong-nhan-duoc-toi-phai-lam-sao'}
}


def checklist(sources, approved=False, general_approved=False, release_approved=False):
    if not approved: return []
    text=' '.join(sources.values()).casefold()
    def has(*words): return any(w in text for w in words)
    keys=[]
    if has('otp','mật khẩu','mã xác thực'): keys.append('KB01')
    if 'momo' in text and has('mất tiền','bất thường','trừ tiền'): keys.append('KB02')
    if 'momo' in text: keys.append('KB03')
    result=[{'guidance_id':k,**RULES[k]} for k in keys]
    transfer=has('chuyển tiền','chuyển khoản','thanh toán','xin vay','đặt cọc','mượn','chuyển thêm','gửi tiền','chuyển nhầm','nộp thêm') or bool(re.search(r'\bchuyển\s+\d', text))
    sent=has('đã chuyển','đã gửi tiền','đã đặt cọc','đã gửi một mã','đã gửi mã','đã cung cấp','đã tiết lộ','bị mất tiền','đã bị trừ')
    credential=has('otp','mật khẩu','mã xác thực')
    suspicious=has('tự xưng','tự nhận','giả danh','lừa đảo','tài khoản lạ','người lạ','không rõ họ là ai','không nhận được phản hồi','né tránh','giữ kín','yêu cầu nộp thêm','yêu cầu chuyển thêm','phải chuyển thêm','ngoài ứng dụng')
    # Conditional advice only; keyword detection is not proof of fraud.
    if general_approved:
        general=[]
        if transfer: general.append('KB04')
        if has('cơ quan chức năng','công an','viện kiểm sát','tòa án') and has('chuyển','tiền','xác minh'): general.append('KB05')
        if sent and (suspicious or credential): general.append('KB06')
        result.extend({'guidance_id':k,**GENERAL_RULES[k]} for k in general)
        if release_approved:
            extra=[]
            if has('mượn','xin vay','hỏi vay') and has('người quen','người thân','anh họ','chị họ','bạn cũ','bạn thân','tài khoản mới','số đã lưu','tự xưng','tự nhận'): extra.append('KB07')
            if has('chuyển nhầm','chuyển sai','sai người nhận'): extra.append('KB08')
            if has('ảnh chụp','ảnh giao dịch','hai ảnh','tin nhắn') and (transfer or has('số tiền','xác nhận','người nhận','không khớp')): extra.append('KB09')
            if 'momo' in text and has('tra soát','chờ xử lý','chuyển nhầm','chưa nhận','không nhận','gặp sự cố'): extra.append('KB10')
            result.extend({'guidance_id':k,**RELEASE_RULES[k]} for k in extra)
    return result
