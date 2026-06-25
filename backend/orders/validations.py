def validate_payment_number(number):
    """
    Валидация номера карты/счёта.
    Возвращает (is_valid, error_message).
    """
    if not number or not number.isdigit():
        return False, 'Номер должен содержать только цифры'

    if len(number) > 8:
        return False, 'Номер должен быть не длиннее 8 цифр'

    if int(number) % 2 != 0:
        return False, 'Номер должен быть чётным'

    return True, None


def process_payment(order, number):
    """
    Имитация оплаты.
    Возвращает статус заказа.
    """
    if int(number) % 10 == 0:
        order.status = 'error'
        order.error_text = 'Ошибка оплаты: номер заканчивается на 0'
    else:
        order.status = 'paid'

    order.save()
    return order.status
