window.xacNhanThanhToan = function(button) {
    const amount = window.prompt('Sau khi kiểm tra giao dịch thực tế, nhập tổng số tiền đã nhận (VNĐ). Phải đủ ' + Number(button.dataset.total).toLocaleString('vi-VN') + ' đ.', '');
    if (amount === null) return false;
    if (!/^\d+$/.test(amount) || Number(amount) < Number(button.dataset.total)) {
        alert('Số tiền chưa đủ hoặc không hợp lệ.'); return false;
    }
    if (!window.confirm('Xác nhận đã thực nhận ' + Number(amount).toLocaleString('vi-VN') + ' đ?')) return false;
    const token = document.querySelector('input[name="csrfmiddlewaretoken"]');
    if (!token) { alert('Không tìm thấy mã bảo mật. Hãy tải lại trang.'); return false; }
    const form = document.createElement('form');
    form.method = 'POST'; form.action = button.dataset.url;
    for (const [name, value] of Object.entries({csrfmiddlewaretoken: token.value, so_tien_da_nhan: amount})) {
        const input = document.createElement('input'); input.type = 'hidden'; input.name = name; input.value = value; form.appendChild(input);
    }
    document.body.appendChild(form); button.disabled = true; form.submit(); return false;
};
