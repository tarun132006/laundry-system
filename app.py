from flask import Flask, render_template, request, redirect, url_for, flash
from database import get_db
import json

app = Flask(__name__)
app.secret_key = 'laundry_secret_key'

GARMENT_PRICES = {
    'shirt': 50,
    'pants': 60,
    'saree': 120,
    'jacket': 150,
    'bedsheet': 100,
    'towel': 40,
    'dress': 110,
    'kurta': 70
}

@app.route('/')
def index():
    conn = get_db()
    cursor = conn.cursor()

    status_filter = request.args.get('status', '')
    search = request.args.get('search', '')

    cursor.execute('SELECT * FROM customers')
    all_customers = cursor.fetchall()

    query = 'SELECT * FROM orders WHERE 1=1'
    params = []

    if status_filter:
        query += ' AND status = ?'
        params.append(status_filter)

    if search:
        matching_ids = [
            c['id'] for c in all_customers
            if search.lower() in c['name'].lower() or search in c['phone']
        ]
        if matching_ids:
            placeholders = ','.join('?' * len(matching_ids))
            query += f' AND customer_id IN ({placeholders})'
            params.extend(matching_ids)
        else:
            query += ' AND 1=0'

    cursor.execute(query, params)
    orders = cursor.fetchall()

    cursor.execute('SELECT COUNT(*) as total FROM orders')
    total_orders = cursor.fetchone()['total']

    cursor.execute('SELECT SUM(total_price) as revenue FROM orders')
    revenue_row = cursor.fetchone()['revenue']
    total_revenue = revenue_row if revenue_row else 0

    cursor.execute('SELECT status, COUNT(*) as count FROM orders GROUP BY status')
    status_counts_raw = cursor.fetchall()
    status_counts = {row['status']: row['count'] for row in status_counts_raw}

    conn.close()

    return render_template('index.html',
                           customers=all_customers,
                           orders=orders,
                           total_orders=total_orders,
                           total_revenue=total_revenue,
                           status_counts=status_counts,
                           status_filter=status_filter,
                           search=search,
                           garment_prices=GARMENT_PRICES)


@app.route('/add_customer', methods=['GET', 'POST'])
def add_customer():
    if request.method == 'POST':
        name = request.form['name']
        phone = request.form['phone']
        email = request.form.get('email', '')
        address = request.form.get('address', '')
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('INSERT INTO customers (name, phone, email, address) VALUES (?, ?, ?, ?)',
                      (name, phone, email, address))
        conn.commit()
        conn.close()
        flash('Customer added successfully!')
        return redirect(url_for('index'))
    return render_template('add_customer.html')


@app.route('/add_order', methods=['GET', 'POST'])
def add_order():
    if request.method == 'POST':
        customer_id = request.form['customer_id']
        estimated_delivery = request.form.get('estimated_delivery', '')

        garments = request.form.getlist('garment[]')
        quantities = request.form.getlist('quantity[]')

        items_list = []
        total_price = 0

        for garment, qty in zip(garments, quantities):
            garment = garment.strip().lower()
            qty = int(qty)
            if garment and qty > 0:
                price = GARMENT_PRICES.get(garment, 0)
                subtotal = price * qty
                total_price += subtotal
                items_list.append({'garment': garment, 'quantity': qty, 'price': price, 'subtotal': subtotal})

        items_json = json.dumps(items_list)

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('INSERT INTO orders (customer_id, items, total_price, estimated_delivery) VALUES (?, ?, ?, ?)',
                      (customer_id, items_json, total_price, estimated_delivery))
        conn.commit()
        conn.close()
        flash('Order added successfully!')
        return redirect(url_for('index'))

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM customers')
    customers = cursor.fetchall()
    conn.close()
    return render_template('add_order.html', customers=customers, garment_prices=GARMENT_PRICES)


@app.route('/update_status/<int:order_id>', methods=['GET', 'POST'])
def update_status(order_id):
    if request.method == 'POST':
        status = request.form['status']
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('UPDATE orders SET status = ? WHERE id = ?', (status, order_id))
        conn.commit()
        conn.close()
        flash('Order status updated!')
        return redirect(url_for('index'))
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM orders WHERE id = ?', (order_id,))
    order = cursor.fetchone()
    conn.close()
    return render_template('update_status.html', order=order)


@app.route('/view_customer/<int:customer_id>')
def view_customer(customer_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM customers WHERE id = ?', (customer_id,))
    customer = cursor.fetchone()
    cursor.execute('SELECT * FROM orders WHERE customer_id = ?', (customer_id,))
    orders = cursor.fetchall()
    conn.close()

    parsed_orders = []
    for order in orders:
        order_dict = dict(order)
        try:
            order_dict['items_parsed'] = json.loads(order['items'])
        except:
            order_dict['items_parsed'] = []
        parsed_orders.append(order_dict)

    return render_template('view_customer.html', customer=customer, orders=parsed_orders)


@app.route('/delete_customer/<int:customer_id>')
def delete_customer(customer_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM orders WHERE customer_id = ?', (customer_id,))
    cursor.execute('DELETE FROM customers WHERE id = ?', (customer_id,))
    conn.commit()
    conn.close()
    flash('Customer deleted!')
    return redirect(url_for('index'))


@app.route('/delete_order/<int:order_id>')
def delete_order(order_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM orders WHERE id = ?', (order_id,))
    conn.commit()
    conn.close()
    flash('Order deleted!')
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True)