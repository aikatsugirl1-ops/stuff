from jinja2 import Environment, PackageLoader, select_autoescape
env = Environment(
    loader=PackageLoader("yourapp"), // replace "yourapp" with the name of your application package
    autoescape=select_autoescape()
)