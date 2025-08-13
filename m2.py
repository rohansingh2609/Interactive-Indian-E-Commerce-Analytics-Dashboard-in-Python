import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.font import Font
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from sklearn.linear_model import LinearRegression
import seaborn as sns
from tkcalendar import DateEntry

# ----- Data Generation (same as before) -----
np.random.seed(42)
num_records = 12000
start_date = datetime(2024, 1, 1)

cities = ["Mumbai", "Delhi", "Bengaluru", "Hyderabad", "Chennai", "Kolkata", "Pune", "Ahmedabad"]
payment_methods = ["UPI", "Paytm", "PhonePe", "Credit Card", "Debit Card", "Cash on Delivery"]
categories = ["Electronics", "Fashion", "Groceries", "Beauty", "Furniture"]
platforms = ["Website", "Android App", "iOS App"]

def random_date(start, days_range, n):
    return [start + timedelta(days=int(x)) for x in np.random.randint(0, days_range, n)]

def time_segment(hour):
    if 0 <= hour < 6:
        return "Night"
    elif 6 <= hour < 12:
        return "Morning"
    elif 12 <= hour < 18:
        return "Afternoon"
    else:
        return "Evening"

data = pd.DataFrame({
    "date": random_date(start_date, 600, num_records),
    "user_id": np.random.randint(10000, 99999, size=num_records),
    "platform": np.random.choice(platforms, size=num_records, p=[0.4, 0.5, 0.1]),
    "city": np.random.choice(cities, size=num_records),
    "time": np.random.randint(0, 24, size=num_records),
    "payment_method": np.random.choice(payment_methods, size=num_records, p=[0.4, 0.15, 0.15, 0.1, 0.1, 0.1]),
    "category": np.random.choice(categories, size=num_records),
    "order_value": np.round(np.random.normal(1500, 500, num_records), 2),
    "converted": np.random.choice([1, 0], size=num_records, p=[0.75, 0.25]),
    "returned": np.random.choice([1, 0], size=num_records, p=[0.05, 0.95]),
    "ad_spend": 0
})

data["time_segment"] = data["time"].apply(time_segment)
data["quantity"] = np.random.poisson(2, size=num_records) + 1
data["sales"] = (data["order_value"] * data["quantity"]).round(2)
data.loc[data["converted"] == 1, "ad_spend"] = np.random.uniform(10, 50, size=data[data["converted"] == 1].shape[0])
data["date"] = pd.to_datetime(data["date"])
data["days_since"] = (data["date"] - data["date"].min()).dt.days

# ----- UI Setup -----
root = tk.Tk()
root.title("🇮🇳 Interactive Indian E-Commerce Analytics Dashboard")
root.geometry("1400x900")
root.configure(bg="#F7F9FC")

title_font = Font(family="Segoe UI", size=14, weight="bold")
kpi_font = Font(family="Segoe UI", size=18, weight="bold")
kpi_label_font = Font(family="Segoe UI", size=10)

color_primary = "#4B7BEC"
color_success = "#37D67A"
color_warning = "#FFD460"
color_danger = "#FF6B6B"
color_text = "#333333"
color_bg = "#F7F9FC"
color_tile_bg = "white"

# Frames
frame_filters = tk.Frame(root, bg=color_bg)
frame_filters.pack(fill="x", padx=20, pady=10)

frame_kpis = tk.Frame(root, bg=color_bg)
frame_kpis.pack(fill="x", pady=5, padx=20)

frame_charts = tk.Frame(root, bg=color_bg)
frame_charts.pack(fill="both", expand=True, padx=20, pady=10)

# --- Filter widgets ---
tk.Label(frame_filters, text="Start Date:", bg=color_bg).pack(side="left", padx=(0,5))
start_date_entry = DateEntry(frame_filters, width=12, background='darkblue', foreground='white', borderwidth=2)
start_date_entry.set_date(data["date"].min())
start_date_entry.pack(side="left", padx=(0,15))

tk.Label(frame_filters, text="End Date:", bg=color_bg).pack(side="left", padx=(0,5))
end_date_entry = DateEntry(frame_filters, width=12, background='darkblue', foreground='white', borderwidth=2)
end_date_entry.set_date(data["date"].max())
end_date_entry.pack(side="left", padx=(0,15))

tk.Label(frame_filters, text="City:", bg=color_bg).pack(side="left", padx=(0,5))
city_var = tk.StringVar(value="All")
city_options = ["All"] + cities
city_combo = ttk.Combobox(frame_filters, textvariable=city_var, values=city_options, state="readonly", width=15)
city_combo.pack(side="left", padx=(0,15))

tk.Label(frame_filters, text="Category:", bg=color_bg).pack(side="left", padx=(0,5))
category_var = tk.StringVar(value="All")
category_options = ["All"] + categories
category_combo = ttk.Combobox(frame_filters, textvariable=category_var, values=category_options, state="readonly", width=15)
category_combo.pack(side="left", padx=(0,15))

btn_refresh = tk.Button(frame_filters, text="Refresh Dashboard", bg=color_primary, fg="white", padx=15)
btn_refresh.pack(side="left")

# KPI tiles container
kpi_tiles = []

def create_kpi(parent, title, value, fg=color_text, bg=color_tile_bg):
    frame = tk.Frame(parent, bg=bg, bd=1, relief="ridge", padx=20, pady=15)
    label_title = tk.Label(frame, text=title, font=kpi_label_font, fg=fg, bg=bg)
    label_value = tk.Label(frame, text=value, font=kpi_font, fg=fg, bg=bg)
    label_title.pack()
    label_value.pack()
    return frame

def clear_kpis():
    for tile in kpi_tiles:
        tile.destroy()
    kpi_tiles.clear()

# Placeholder for charts canvases so we can clear/redraw
chart_canvases = []

def clear_charts():
    for c in chart_canvases:
        c.get_tk_widget().destroy()
    chart_canvases.clear()

# Update dashboard data & UI
def update_dashboard():
    clear_kpis()
    clear_charts()
    # Get filter values
    try:
        start_d = pd.to_datetime(start_date_entry.get_date())
        end_d = pd.to_datetime(end_date_entry.get_date())
        if start_d > end_d:
            messagebox.showerror("Date Error", "Start date must be before End date")
            return
    except Exception as e:
        messagebox.showerror("Date Error", str(e))
        return

    city_filter = city_var.get()
    category_filter = category_var.get()

    # Filter data
    df = data[(data["date"] >= start_d) & (data["date"] <= end_d)]
    if city_filter != "All":
        df = df[df["city"] == city_filter]
    if category_filter != "All":
        df = df[df["category"] == category_filter]
    if df.empty:
        messagebox.showinfo("No Data", "No data matches the selected filters.")
        return

    # Recalculate derived metrics
    total_revenue = int(df["sales"].sum())
    total_orders = df.shape[0]
    avg_order_value = total_revenue / total_orders if total_orders else 0
    conversion_rate = df["converted"].mean() * 100
    return_rate = df["returned"].mean() * 100

    cac_per_user = df.groupby("user_id")["ad_spend"].sum()
    cac = cac_per_user.mean() if not cac_per_user.empty else 0

    revenue_per_user = df.groupby("user_id")["sales"].sum()
    roas_per_user = (revenue_per_user / cac_per_user).replace([np.inf, -np.inf], np.nan).fillna(0)
    roas = roas_per_user[roas_per_user > 0].mean() if not roas_per_user.empty else 0

    clv_per_user = revenue_per_user - cac_per_user
    clv_per_user = clv_per_user.fillna(0)
    clv = clv_per_user.mean() if not clv_per_user.empty else 0

    # Create KPI tiles
    tiles = [
        ("Total Revenue (₹)", f"₹{total_revenue:,.0f}", color_success),
        ("Total Orders", f"{total_orders:,}", color_primary),
        ("Avg Order Value (₹)", f"₹{avg_order_value:,.2f}", color_warning),
        ("Conversion Rate", f"{conversion_rate:.2f}%", color_success),
        ("Return Rate", f"{return_rate:.2f}%", color_danger),
        ("CAC (₹)", f"₹{cac:,.2f}", color_warning),
        ("ROAS", f"{roas:.2f}", color_success),
        ("CLV (₹)", f"₹{clv:,.2f}", color_primary),
    ]

    for i, (title, val, col) in enumerate(tiles):
        tile = create_kpi(frame_kpis, title, val, fg=col)
        tile.grid(row=0, column=i, padx=10)
        kpi_tiles.append(tile)

    # Train a fresh model on filtered data for sales prediction
    if df.shape[0] > 5:
        model = LinearRegression()
        model.fit(df[["days_since"]], df[["sales"]])
        df["predicted_sales"] = model.predict(df[["days_since"]])
    else:
        df["predicted_sales"] = df["sales"]

    # Set up grid frame for charts: 2 rows x 3 columns
    for r in range(2):
        frame_charts.grid_rowconfigure(r, weight=1)
    for c in range(3):
        frame_charts.grid_columnconfigure(c, weight=1)

    # Chart 1: Sales by City (Bar chart)
    fig1, ax1 = plt.subplots(figsize=(4.5, 3))
    city_sales = df.groupby("city")["sales"].sum().sort_values()
    sns.barplot(x=city_sales.values, y=city_sales.index, ax=ax1, palette="Blues_d")
    ax1.set_title("Sales by City (₹)", fontsize=10)
    ax1.set_xlabel("Sales (₹)")
    ax1.set_ylabel("")
    fig1.tight_layout()
    canvas1 = FigureCanvasTkAgg(fig1, master=frame_charts)
    canvas1.get_tk_widget().grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
    canvas1.draw()
    chart_canvases.append(canvas1)

    # Chart 2: Payment Method Distribution (Pie chart)
    fig2, ax2 = plt.subplots(figsize=(4.5, 3))
    pm_counts = df["payment_method"].value_counts()
    ax2.pie(pm_counts, labels=pm_counts.index, autopct="%1.1f%%", startangle=140, colors=sns.color_palette("pastel"))
    ax2.set_title("Payment Method Distribution", fontsize=10)
    canvas2 = FigureCanvasTkAgg(fig2, master=frame_charts)
    canvas2.get_tk_widget().grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
    canvas2.draw()
    chart_canvases.append(canvas2)

    # Chart 3: Orders by Time of Day (Bar chart)
    fig3, ax3 = plt.subplots(figsize=(4.5, 3))
    time_orders = df.groupby("time_segment").size().reindex(["Morning", "Afternoon", "Evening", "Night"])
    sns.barplot(x=time_orders.index, y=time_orders.values, ax=ax3, palette="coolwarm")
    ax3.set_title("Orders by Time of Day", fontsize=10)
    ax3.set_xlabel("Time Segment")
    ax3.set_ylabel("Orders")
    fig3.tight_layout()
    canvas3 = FigureCanvasTkAgg(fig3, master=frame_charts)
    canvas3.get_tk_widget().grid(row=0, column=2, sticky="nsew", padx=10, pady=10)
    canvas3.draw()
    chart_canvases.append(canvas3)

    # Chart 4: Platform Split (Pie chart)
    fig4, ax4 = plt.subplots(figsize=(4.5, 3))
    platform_counts = df["platform"].value_counts()
    ax4.pie(platform_counts, labels=platform_counts.index, autopct="%1.1f%%", startangle=140, colors=sns.color_palette("muted"))
    ax4.set_title("Platform Split", fontsize=10)
    canvas4 = FigureCanvasTkAgg(fig4, master=frame_charts)
    canvas4.get_tk_widget().grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
    canvas4.draw()
    chart_canvases.append(canvas4)

    # Chart 5: Sales Trend (Actual vs Predicted)
    fig5, ax5 = plt.subplots(figsize=(4.5, 3))
    daily = df.groupby("date")[["sales", "predicted_sales"]].mean().reset_index()
    ax5.plot(daily["date"], daily["sales"], label="Actual Sales", color="#4B7BEC")
    ax5.plot(daily["date"], daily["predicted_sales"], label="Predicted Sales", color="#FF6B6B", linestyle="--")
    ax5.set_title("Sales Trend (₹)", fontsize=10)
    ax5.set_xlabel("Date")
    ax5.set_ylabel("Sales")
    ax5.legend(fontsize=8)
    fig5.autofmt_xdate()
    fig5.tight_layout()
    canvas5 = FigureCanvasTkAgg(fig5, master=frame_charts)
    canvas5.get_tk_widget().grid(row=1, column=1, sticky="nsew", padx=10, pady=10)
    canvas5.draw()
    chart_canvases.append(canvas5)

    # Chart 6: Conversion Rate by Payment Method (Bar chart)
    fig6, ax6 = plt.subplots(figsize=(4.5, 3))
    conv_payment = df.groupby("payment_method")["converted"].mean().sort_values()
    sns.barplot(x=conv_payment.values * 100, y=conv_payment.index, ax=ax6, palette="Greens_d")
    ax6.set_title("Conversion Rate by Payment Method (%)", fontsize=10)
    ax6.set_xlabel("Conversion Rate (%)")
    ax6.set_ylabel("")
    fig6.tight_layout()
    canvas6 = FigureCanvasTkAgg(fig6, master=frame_charts)
    canvas6.get_tk_widget().grid(row=1, column=2, sticky="nsew", padx=10, pady=10)
    canvas6.draw()
    chart_canvases.append(canvas6)

# Bind refresh button
btn_refresh.config(command=update_dashboard)

# Initial load
update_dashboard()

root.mainloop()
