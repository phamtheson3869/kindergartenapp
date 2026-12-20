def format_vnd(amount):
    """Định dạng tiền VNĐ (VD: 1.500.000 đ)."""
    try:
        return f"{float(amount):,.0f}".replace(",", ".") + " đ"
    except (TypeError, ValueError):
        return "0 đ"


def check_fever(temperature, threshold=37.5):
    """Kiểm tra trẻ sốt (> 37.5°C)."""
    try:
        return float(temperature) > float(threshold)
    except (TypeError, ValueError):
        return False
