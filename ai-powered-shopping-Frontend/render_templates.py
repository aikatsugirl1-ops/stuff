import os
from types import SimpleNamespace
from urllib.parse import urlencode

from jinja2 import Environment, FileSystemLoader, select_autoescape

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, 'templates')
OUTPUT_DIR = os.path.join(BASE_DIR, 'renders')


def url_for(endpoint, **values):
    if endpoint == 'static':
        return f"/static/{values.get('filename', '')}"

    routes = {
        'index': '/',
        'products': '/products',
        'product_detail': '/product/' + values.pop('slug', ''),
        'cart': '/cart',
        'cart_add': '/cart/add/' + str(values.pop('product_id', '')),
        'checkout': '/checkout',
        'login': '/login',
        'account': '/account',
        'forgot_password': '/forgot-password',
        'register': '/register',
    }

    path = routes.get(endpoint, f'/{endpoint}')
    query = {k: v for k, v in values.items() if v is not None and v != ''}
    if query:
        path = f"{path}?{urlencode(query)}"
    return path


def get_flashed_messages(with_categories=False):
    return [] if not with_categories else []


def csrf_token():
    return ''


def make_obj(**kwargs):
    return SimpleNamespace(**kwargs)


def make_category(name, slug):
    return make_obj(name=name, slug=slug)


def make_product(name, slug, category, price, rating=4.5, review_count=38, in_stock=True, stock=12, image_url=None, description=None):
    return make_obj(
        id=slug.replace('-', '')[:8],
        name=name,
        slug=slug,
        category=category,
        price=price,
        rating=rating,
        review_count=review_count,
        in_stock=in_stock,
        stock=stock,
        image_url=image_url,
        description=description or 'A premium toy chosen just for you.',
    )


def build_context():
    categories = [
        make_category('Plushies', 'plushies'),
        make_category('Action Figures', 'action-figures'),
        make_category('Puzzles', 'puzzles'),
        make_category('Educational', 'educational'),
    ]

    featured_products = [
        make_product('Galaxy Plush Bear', 'galaxy-plush-bear', categories[0], 24.99, rating=4.8, review_count=210, image_url='/static/img/plushie.jpg'),
        make_product('Robot Explorer', 'robot-explorer', categories[1], 39.99, rating=4.7, review_count=124, image_url='/static/img/robot.jpg'),
        make_product('Mystery Puzzle Box', 'mystery-puzzle-box', categories[2], 18.50, rating=4.9, review_count=82, image_url='/static/img/puzzle.jpg'),
    ]

    popular_products = [
        make_product('Dino Adventure Set', 'dino-adventure-set', categories[1], 29.95, rating=4.6, review_count=134, image_url='/static/img/dino.jpg'),
        make_product('Alphabet Learning Mat', 'alphabet-learning-mat', categories[3], 22.00, rating=4.5, review_count=91, image_url='/static/img/mat.jpg'),
        make_product('Rainbow Plush Fox', 'rainbow-plush-fox', categories[0], 19.95, rating=4.4, review_count=57, image_url='/static/img/fox.jpg'),
        make_product('Mini Marble Maze', 'mini-marble-maze', categories[2], 15.25, rating=4.3, review_count=68, image_url='/static/img/maze.jpg'),
    ]

    products = featured_products + popular_products

    cart_items = [
        make_obj(
            id=1,
            product=products[0],
            quantity=2,
        ),
        make_obj(
            id=2,
            product=products[1],
            quantity=1,
        ),
    ]

    subtotal = sum(item.product.price * item.quantity for item in cart_items)
    discount = 5.0
    shipping = 0.0
    tax = round(subtotal * 0.08, 2)
    total = round(subtotal - discount + shipping + tax, 2)

    return {
        'url_for': url_for,
        'current_user': make_obj(is_authenticated=False),
        'get_flashed_messages': get_flashed_messages,
        'csrf_token': csrf_token,
        'request': make_obj(args={}, form={}),
        'featured_products': featured_products,
        'popular_products': popular_products,
        'categories': categories,
        'products': products,
        'total_count': len(products),
        'sort': 'name',
        'page': 1,
        'pages': 1,
        'product': products[0],
        'cart_items': cart_items,
        'cart_count': sum(i.quantity for i in cart_items),
        'subtotal': subtotal,
        'discount': discount,
        'shipping': shipping,
        'tax': tax,
        'total': total,
        'form': None,
        'register_form': None,
        'active_tab': 'signin',
    }


def render_all():
    env = Environment(
        loader=FileSystemLoader(TEMPLATE_DIR),
        autoescape=select_autoescape(['html', 'xml']),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.globals.update(
        url_for=url_for,
        get_flashed_messages=get_flashed_messages,
        csrf_token=csrf_token,
        current_user=make_obj(is_authenticated=False),
        request=make_obj(args={}, form={}),
    )

    context = build_context()

    templates = [
        'index.html',
        'products.html',
        'product_detail.html',
        'cart.html',
        'login.html',
    ]

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for template_name in templates:
        template = env.get_template(template_name)
        output_path = os.path.join(OUTPUT_DIR, template_name)
        data = context.copy()

        if template_name == 'products.html':
            data['request'] = make_obj(args={'q': '', 'category': ''}, form={})
        elif template_name == 'product_detail.html':
            data['product'] = context['product']
        elif template_name == 'login.html':
            data['active_tab'] = 'signin'

        rendered_html = template.render(**data)
        with open(output_path, 'w', encoding='utf-8') as output_file:
            output_file.write(rendered_html)
        print(f'Rendered {template_name} -> {output_path}')


if __name__ == '__main__':
    render_all()
