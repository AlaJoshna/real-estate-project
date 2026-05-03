from flask import Flask, request, jsonify, send_from_directory,render_template
import mysql.connector
import os
from flask import jsonify
app = Flask(__name__)



# =========================
# DATABASE CONNECTION
# =========================
@app.route("/api/properties")
def properties():
    return jsonify([
        {"name": "Villa", "price": 500000}
    ])




def get_db():
    conn = mysql.connector.connect(
        host=os.getenv("MYSQL_HOST"),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DATABASE"),
        port = int(os.getenv("MYSQL_PORT") or 3306)
    )
    return conn

print("READY (No global DB connection)")

@app.after_request
def add_header(response):
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response


# =========================
# ANALYTICS
# =========================


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/analytics")
def analytics():
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)

        cursor.execute("""
            SELECT DATE_FORMAT(Date, '%m') AS month, COUNT(*) AS value
            FROM `Transaction`
            GROUP BY month
        """)
        monthly = cursor.fetchall()

        cursor.execute("""
            SELECT pt.Type_Name AS label, COUNT(*) AS value
            FROM Property p
            JOIN Property_Type pt ON p.Type_ID = pt.Type_ID
            GROUP BY pt.Type_Name
        """)
        by_type = cursor.fetchall()

        cursor.execute("""
            SELECT Status AS label, COUNT(*) AS value
            FROM Property
            GROUP BY Status
        """)
        by_status = cursor.fetchall()

        cursor.execute("""
            SELECT l.City AS label, COUNT(*) AS value
            FROM Property p
            JOIN Location l ON p.Location_ID = l.Location_ID
            GROUP BY l.City
        """)
        by_city = cursor.fetchall()

        cursor.execute("""
            SELECT a.Name AS label, COUNT(t.Transaction_ID) AS value
            FROM Agent a
            LEFT JOIN `Transaction` t ON a.Agent_ID = t.Agent_ID
            GROUP BY a.Agent_ID
        """)
        agent_perf = cursor.fetchall()

        cursor.close()
        db.close()

        return jsonify({
            "monthly": monthly,
            "by_type": by_type,
            "by_status": by_status,
            "by_city": by_city,
            "agent_perf": agent_perf
        })

    except Exception as e:
        print("ANALYTICS ERROR:", e)
        return {"error": str(e)}, 500


# =========================
# STATS
# =========================
@app.route("/api/stats")
def stats():
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)

        cursor.execute("SELECT COUNT(*) AS total FROM Property")
        properties = cursor.fetchone()["total"]

        cursor.execute("SELECT COUNT(*) AS total FROM Client")
        clients = cursor.fetchone()["total"]

        cursor.execute("SELECT COUNT(*) AS total FROM `Transaction`")
        transactions = cursor.fetchone()["total"]

        cursor.execute("SELECT COUNT(*) AS total FROM Inquiry")
        inquiries = cursor.fetchone()["total"]

        cursor.execute("SELECT COUNT(*) AS total FROM Property WHERE Status='Available'")
        available = cursor.fetchone()["total"]

        cursor.execute("SELECT IFNULL(SUM(Amount),0) AS revenue FROM Payment")
        revenue = cursor.fetchone()["revenue"]

        cursor.close()
        db.close()

        return jsonify({
            "properties": properties,
            "clients": clients,
            "transactions": transactions,
            "inquiries": inquiries,
            "available": available,
            "revenue": revenue
        })

    except Exception as e:
        print("STATS ERROR:", e)
        return {"error": str(e)}, 500


# =========================
# PROPERTIES
# =========================
@app.route("/api/properties", methods=["GET"])
def get_properties():
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)

        query = """
            SELECT p.*, pt.Type_Name AS type_name, l.City AS city, l.State AS state, a.Name AS agent_name
            FROM Property p
            LEFT JOIN Property_Type pt ON p.Type_ID = pt.Type_ID
            LEFT JOIN Location l ON p.Location_ID = l.Location_ID
            LEFT JOIN Agent a ON p.Agent_ID = a.Agent_ID
            ORDER BY p.Property_ID DESC
        """

        limit = request.args.get('limit', type=int)
        if limit:
            query += f" LIMIT {limit}"

        cursor.execute(query)

        data = cursor.fetchall()
        
        # Format keys for frontend compatibility
        formatted_data = []
        for row in data:
            formatted_data.append({
                "property_id": row["Property_ID"],
                "title": row["Title"],
                "price": row["Price"],
                "size": row["Size"],
                "status": row["Status"],
                "type_name": row["type_name"],
                "city": row["city"],
                "state": row["state"],
                "agent_name": row["agent_name"],
                "type_id": row["Type_ID"],
                "location_id": row["Location_ID"],
                "agent_id": row["Agent_ID"]
            })

        cursor.close()
        db.close()

        return jsonify(formatted_data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/properties", methods=["POST"])
def add_property():
    try:
        db = get_db()
        cursor = db.cursor()

        d = request.json
        city = d.get("city")
        state = "Unknown"

        if not city:
            return jsonify({"error": "City is required"}), 400

        cursor.execute("SELECT Location_ID FROM Location WHERE City = %s LIMIT 1", (city,))
        loc_row = cursor.fetchone()
        
        if loc_row:
            location_id = loc_row[0]
        else:
            cursor.execute("INSERT INTO Location (City, State) VALUES (%s, %s)", (city, state))
            location_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO Property (Title, Price, Size, Status, Type_ID, Location_ID, Agent_ID)
            VALUES (%s,%s,%s,%s,%s,%s,%s)
        """, (d["title"], d["price"], d["size"], d["status"],
            d["type_id"], location_id, d["agent_id"]))

        db.commit()
        cursor.close()
        db.close()

        return jsonify({"message": "Property added"})
    except Exception as e:
        if 'db' in locals() and db.is_connected():
            db.rollback()
        return jsonify({"error": str(e)}), 500

@app.route("/api/properties/<int:prop_id>", methods=["PUT"])
def update_property(prop_id):
    try:
        db = get_db()
        cursor = db.cursor()
        d = request.json
        
        city = d.get("city")
        state = "Unknown"

        if not city:
            return jsonify({"error": "City is required"}), 400

        cursor.execute("SELECT Location_ID FROM Location WHERE City = %s LIMIT 1", (city,))
        loc_row = cursor.fetchone()
        
        if loc_row:
            location_id = loc_row[0]
        else:
            cursor.execute("INSERT INTO Location (City, State) VALUES (%s, %s)", (city, state))
            location_id = cursor.lastrowid

        cursor.execute("""
            UPDATE Property 
            SET Title=%s, Price=%s, Size=%s, Status=%s, Type_ID=%s, Location_ID=%s, Agent_ID=%s
            WHERE Property_ID=%s
        """, (d["title"], d["price"], d["size"], d["status"],
            d["type_id"], location_id, d["agent_id"], prop_id))

        db.commit()
        cursor.close()
        db.close()

        return jsonify({"message": "Property updated"})
    except Exception as e:
        if 'db' in locals() and db.is_connected():
            db.rollback()
        return jsonify({"error": str(e)}), 500


# =========================
# CLIENTS
# =========================
@app.route("/api/clients", methods=["GET"])
def get_clients():
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)

        cursor.execute("SELECT Client_ID AS client_id, Name AS name, Phone AS phone, Email AS email, Budget AS budget FROM Client")
        data = cursor.fetchall()

        cursor.close()
        db.close()

        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/clients", methods=["POST"])
def add_client():
    try:
        db = get_db()
        cursor = db.cursor()

        d = request.json

        cursor.execute("""
            INSERT INTO Client (Name, Phone, Email, Budget)
            VALUES (%s,%s,%s,%s)
        """, (d["name"], d["phone"], d["email"], d["budget"]))

        db.commit()
        cursor.close()
        db.close()

        return jsonify({"message": "Client added"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# =========================
# AGENTS
# =========================
@app.route("/api/agents", methods=["GET"])
def get_agents():
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)

        cursor.execute("""
            SELECT a.Agent_ID AS agent_id, a.Name AS name, a.Phone AS phone, a.Email AS email, a.Commission AS commission,
            COUNT(DISTINCT p.Property_ID) AS properties_managed,
            COUNT(DISTINCT t.Transaction_ID) AS transactions_done
            FROM Agent a
            LEFT JOIN Property p ON a.Agent_ID = p.Agent_ID
            LEFT JOIN `Transaction` t ON a.Agent_ID = t.Agent_ID
            GROUP BY a.Agent_ID
        """)

        data = cursor.fetchall()
        cursor.close()
        db.close()

        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# =========================
# TRANSACTIONS
# =========================
@app.route("/api/transactions", methods=["GET"])
def get_transactions():
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)

        cursor.execute("""
            SELECT t.Transaction_ID AS txn_id,
                   p.Title AS property_title,
                   c.Name AS client_name,
                   a.Name AS agent_name,
                   t.Type AS type, t.Date AS date,
                   py.Amount AS payment_amount,
                   py.Mode AS payment_mode
            FROM `Transaction` t
            JOIN Property p ON t.Property_ID = p.Property_ID
            JOIN Client c ON t.Client_ID = c.Client_ID
            JOIN Agent a ON t.Agent_ID = a.Agent_ID
            LEFT JOIN Payment py ON t.Transaction_ID = py.Transaction_ID
        """)

        data = cursor.fetchall()
        cursor.close()
        db.close()

        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/transactions", methods=["POST"])
def add_transaction():
    try:
        db = get_db()
        cursor = db.cursor()

        d = request.json

        # Begin logical transaction
        cursor.execute("""
            INSERT INTO `Transaction` (Property_ID, Client_ID, Agent_ID, Date, Type)
            VALUES (%s,%s,%s,%s,%s)
        """, (d["property_id"], d["client_id"], d["agent_id"],
            d["date"], d["type"]))

        txn_id = cursor.lastrowid

        if "amount" in d and d["amount"]:
            cursor.execute("""
                INSERT INTO Payment (Transaction_ID, Amount, Payment_Date, Mode)
                VALUES (%s,%s,%s,%s)
            """, (txn_id, float(d["amount"]), d["date"], d.get("mode", "Bank Transfer")))
            
        # Update property status if transaction type is Sale
        if d.get("type", "").lower() == "sale":
             cursor.execute("""
                 UPDATE Property SET Status = 'Sold' WHERE Property_ID = %s
             """, (d["property_id"],))

        db.commit()
        cursor.close()
        db.close()

        return jsonify({"message": "Transaction added successfully"})
    except Exception as e:
        if db:
            db.rollback()
        print("TRANSACTION ERROR:", e)
        return jsonify({"error": str(e)}), 500


# =========================
# INQUIRIES
# =========================
@app.route("/api/inquiries", methods=["GET"])
def get_inquiries():
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)

        cursor.execute("""
            SELECT i.Inquiry_ID AS inquiry_id,
                   c.Name AS client_name,
                   c.Phone AS client_phone,
                   p.Title AS property_title,
                   i.Message AS message,
                   i.Date AS date
            FROM Inquiry i
            JOIN Client c ON i.Client_ID = c.Client_ID
            JOIN Property p ON i.Property_ID = p.Property_ID
        """)

        data = cursor.fetchall()
        cursor.close()
        db.close()

        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/inquiries", methods=["POST"])
def add_inquiry():
    try:
        db = get_db()
        cursor = db.cursor()

        d = request.json

        cursor.execute("""
            INSERT INTO Inquiry (Client_ID, Property_ID, Date, Message)
            VALUES (%s,%s,%s,%s)
        """, (d["client_id"], d["property_id"], d["date"], d["message"]))

        db.commit()
        cursor.close()
        db.close()

        return jsonify({"message": "Inquiry added"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# =========================
# LOOKUPS
# =========================
@app.route("/api/lookup/types")
def types():
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)

        cursor.execute("SELECT Type_ID AS type_id, Type_Name AS type_name FROM Property_Type")
        data = cursor.fetchall()

        cursor.close()
        db.close()

        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/lookup/locations")
def locations():
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)

        cursor.execute("SELECT Location_ID AS location_id, City AS city, State AS state FROM Location")
        data = cursor.fetchall()

        cursor.close()
        db.close()

        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/lookup/agents-simple")
def agents_simple():
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)

        cursor.execute("SELECT Agent_ID AS agent_id, Name AS name FROM Agent")
        data = cursor.fetchall()

        cursor.close()
        db.close()

        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/lookup/clients-simple")
def clients_simple():
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)

        cursor.execute("SELECT Client_ID AS client_id, Name AS name FROM Client")
        data = cursor.fetchall()

        cursor.close()
        db.close()

        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/lookup/properties-simple")
def properties_simple():
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)

        cursor.execute("SELECT Property_ID AS property_id, Title AS title FROM Property WHERE Status='Available'")
        data = cursor.fetchall()

        cursor.close()
        db.close()

        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# =========================
# FRONTEND
# =========================

@app.route("/<path:path>")
def static_proxy(path):
    # Route other static files like css, js, images
    return send_from_directory("static", path)

@app.route('/favicon.ico')
def favicon():
    return '', 204

# =========================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)