import base64

def hideString(text):

    if not isinstance(text, str):
        raise TypeError("hideString needs a string, not " + str(type(text)))

    encoded = base64.b64encode(text.encode())

    numbers = []
    for b in encoded:
        numbers.append(b)

    code = 'base64.b64decode(bytes(' + str(numbers) + ')).decode()'
    return code
