import iyzipay
try:
    options = iyzipay.Options()
    print("iyzipay.Options exists")
except AttributeError:
    print("iyzipay.Options DOES NOT exist")

try:
    from iyzipay.options import Options
    print("iyzipay.options.Options exists")
except ImportError:
    print("iyzipay.options.Options DOES NOT exist")
