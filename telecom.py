
import tkinter as tk
from tkinter import ttk, messagebox
import datetime
import random
import os
import sys
import re

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)

# FILE LOCATION

if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

BILL_FILE = os.path.join(BASE_DIR, "Customer_Bill.txt")

# MAIN WINDOW

root = tk.Tk()
root.title("Lovely Telecom Billing")
root.geometry("680x950")
root.configure(bg="#14213D")
root.resizable(True, True)

current_bill = ""
bill_saved = False
current_bill_details = {}


# PLAN BENEFITS

def get_benefits(plan):
    benefits = {
        "299": "1.5GB Data per day + Unlimited Calls",
        "499": "2GB Data per day + Unlimited Calls",
        "699": "3GB Data per day + Unlimited Calls",
        "999": "Unlimited Data + Unlimited Calls"
    }
    return benefits.get(plan, "")


def update_plan(event=None):
    plan = plan_var.get()
    benefits_label.config(text=get_benefits(plan))


# GENERATE BILL

def generate_bill():
    global current_bill, bill_saved, current_bill_details

    name = name_entry.get().strip()
    mobile = mobile_entry.get().strip()
    plan = plan_var.get()

    if not name:
        messagebox.showwarning("Missing Details", "Please enter customer name.")
        return

    if not mobile.isdigit() or len(mobile) != 10:
        messagebox.showwarning("Invalid Number", "Enter a valid 10-digit mobile number.")
        return

    amount = int(plan)
    gst = amount * 0.18
    total = amount + gst

    bill_id = random.randint(10000, 99999)
    date_time = datetime.datetime.now().strftime("%d-%m-%Y %I:%M %p")

    current_bill_details = {
        "bill_id": bill_id,
        "date_time": date_time,
        "name": name,
        "mobile": mobile,
        "plan": amount,
        "benefits": get_benefits(plan),
        "gst": gst,
        "total": total
    }

    current_bill = (
        "          LOVELY TELECOM BILL\n"
        "----------------------------------------\n"
        f"Bill ID: {bill_id}\n"
        f"Date & Time: {date_time}\n"
        f"Customer: {name}\n"
        f"Mobile: {mobile}\n"
        f"Plan: Rs. {amount}\n"
        f"Benefits: {get_benefits(plan)}\n"
        f"GST (18%): Rs. {gst:.2f}\n"
        "----------------------------------------\n"
        f"Total Bill: Rs. {total:.2f}\n"
        "----------------------------------------\n"
        "       Thank you for choosing us!"
    )

    bill_saved = False

    result.config(state="normal")
    result.delete("1.0", tk.END)
    result.insert(tk.END, current_bill)
    result.config(state="disabled")


# SAVE BILL

def save_bill():
    global bill_saved

    if not current_bill:
        messagebox.showwarning("No Bill", "Please generate a bill first.")
        return

    if bill_saved:
        messagebox.showinfo("Already Saved", "This bill is already saved.")
        return

    try:
        with open(BILL_FILE, "a", encoding="utf-8") as file:
            file.write(current_bill + "\n")
            file.write("-" * 40 + "\n")

        bill_saved = True
        messagebox.showinfo("Success", "Bill saved successfully!")

    except Exception as error:
        messagebox.showerror("Save Error", str(error))


# VIEW BILL HISTORY

def view_history():
    history_window = tk.Toplevel(root)
    history_window.title("Customer Bill History")
    history_window.geometry("600x650")
    history_window.configure(bg="#14213D")

    tk.Label(
        history_window,
        text="CUSTOMER BILL HISTORY",
        font=("Arial", 16, "bold"),
        bg="#14213D",
        fg="white"
    ).pack(pady=15)

    frame = tk.Frame(history_window)
    frame.pack(fill="both", expand=True, padx=15, pady=10)

    scrollbar = tk.Scrollbar(frame)
    scrollbar.pack(side="right", fill="y")

    history_text = tk.Text(
        frame,
        font=("Consolas", 10),
        bg="#F8F9FA",
        fg="#14213D",
        yscrollcommand=scrollbar.set
    )
    history_text.pack(side="left", fill="both", expand=True)
    scrollbar.config(command=history_text.yview)

    if os.path.exists(BILL_FILE):
        with open(BILL_FILE, "r", encoding="utf-8") as file:
            history_text.insert(tk.END, file.read())
    else:
        history_text.insert(tk.END, "No bill history found.")

    history_text.config(state="disabled")

    tk.Button(
        history_window,
        text="Close",
        command=history_window.destroy,
        bg="#087E83",
        fg="white",
        font=("Arial", 11, "bold")
    ).pack(pady=10)


# SEARCH BILL

def search_bill():
    mobile = search_entry.get().strip()

    if not mobile.isdigit() or len(mobile) != 10:
        messagebox.showwarning("Invalid Number", "Enter a valid 10-digit mobile number.")
        return

    search_result.config(state="normal")
    search_result.delete("1.0", tk.END)

    if not os.path.exists(BILL_FILE):
        search_result.insert(tk.END, "No bill history found.")
        search_result.config(state="disabled")
        return

    try:
        with open(BILL_FILE, "r", encoding="utf-8") as file:
            content = file.read()

        records = re.split(r"(?=LOVELY TELECOM BILL)", content)
        found = False

        for record in records:
            if re.search(rf"Mobile:\s*{re.escape(mobile)}\b", record):
                search_result.insert(tk.END, record.strip() + "\n\n")
                found = True

        if not found:
            search_result.insert(tk.END, "No bill found for this mobile number.")

    except Exception as error:
        search_result.insert(tk.END, f"Search error: {error}")

    search_result.config(state="disabled")


# MONTHLY SALES REPORT WITH GRAND TOTAL

def monthly_sales_report():
    if not os.path.exists(BILL_FILE):
        messagebox.showinfo("No Records", "No saved bill records found.")
        return

    try:
        with open(BILL_FILE, "r", encoding="utf-8") as file:
            content = file.read()

        records = re.split(r"(?=LOVELY TELECOM BILL)", content)
        monthly_data = {}

        for record in records:
            date_match = re.search(r"Date & Time:\s*(.+)", record)
            gst_match = re.search(r"GST \(18%\):\s*Rs\.\s*([\d.]+)", record)
            total_match = re.search(r"Total Bill:\s*Rs\.\s*([\d.]+)", record)

            if not date_match or not gst_match or not total_match:
                continue

            try:
                bill_date = datetime.datetime.strptime(
                    date_match.group(1).strip(),
                    "%d-%m-%Y %I:%M %p"
                )
            except ValueError:
                continue

            month_key = bill_date.strftime("%Y-%m")
            month_name = bill_date.strftime("%B %Y")

            if month_key not in monthly_data:
                monthly_data[month_key] = {
                    "month": month_name,
                    "bills": 0,
                    "gst": 0.0,
                    "total": 0.0
                }

            monthly_data[month_key]["bills"] += 1
            monthly_data[month_key]["gst"] += float(gst_match.group(1))
            monthly_data[month_key]["total"] += float(total_match.group(1))

        if not monthly_data:
            messagebox.showinfo(
                "No Records",
                "No valid saved bills found for the report."
            )
            return

        report_window = tk.Toplevel(root)
        report_window.title("Monthly Sales Report")
        report_window.geometry("780x600")
        report_window.configure(bg="#14213D")
        report_window.resizable(True, True)

        tk.Label(
            report_window,
            text="MONTHLY SALES REPORT",
            font=("Arial", 19, "bold"),
            bg="#14213D",
            fg="white"
        ).pack(pady=15)

        tk.Label(
            report_window,
            text="Summary of all saved customer bills",
            font=("Arial", 11),
            bg="#14213D",
            fg="#FCA311"
        ).pack(pady=3)

        columns = ("month", "bills", "gst", "total")

        table_frame = tk.Frame(report_window, bg="#14213D")
        table_frame.pack(fill="both", expand=True, padx=18, pady=10)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical")
        scrollbar.pack(side="right", fill="y")

        report_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            yscrollcommand=scrollbar.set,
            height=12
        )

        report_table.heading("month", text="Month")
        report_table.heading("bills", text="Total Bills")
        report_table.heading("gst", text="Total GST (Rs.)")
        report_table.heading("total", text="Total Sales (Rs.)")

        report_table.column("month", width=170, anchor="center")
        report_table.column("bills", width=120, anchor="center")
        report_table.column("gst", width=170, anchor="center")
        report_table.column("total", width=180, anchor="center")

        report_table.pack(fill="both", expand=True)
        scrollbar.config(command=report_table.yview)

        grand_bills = sum(
            data["bills"] for data in monthly_data.values()
        )
        grand_gst = sum(
            data["gst"] for data in monthly_data.values()
        )
        grand_total = sum(
            data["total"] for data in monthly_data.values()
        )

        for key in sorted(monthly_data.keys()):
            data = monthly_data[key]

            report_table.insert(
                "",
                tk.END,
                values=(
                    data["month"],
                    data["bills"],
                    f"{data['gst']:.2f}",
                    f"{data['total']:.2f}"
                )
            )

        # SEPARATE GRAND TOTAL SECTION

        total_frame = tk.Frame(
            report_window,
            bg="#087E83",
            padx=10,
            pady=12
        )
        total_frame.pack(fill="x", padx=18, pady=10)

        tk.Label(
            total_frame,
            text="GRAND TOTAL",
            font=("Arial", 14, "bold"),
            bg="#087E83",
            fg="white"
        ).pack(pady=4)

        tk.Label(
            total_frame,
            text=f"Total Bills: {grand_bills}",
            font=("Arial", 11, "bold"),
            bg="#087E83",
            fg="white"
        ).pack(pady=2)

        tk.Label(
            total_frame,
            text=f"Total GST: Rs. {grand_gst:.2f}",
            font=("Arial", 11, "bold"),
            bg="#087E83",
            fg="white"
        ).pack(pady=2)

        tk.Label(
            total_frame,
            text=f"Total Sales: Rs. {grand_total:.2f}",
            font=("Arial", 12, "bold"),
            bg="#087E83",
            fg="white"
        ).pack(pady=4)

        tk.Button(
            report_window,
            text="Close",
            command=report_window.destroy,
            bg="#FCA311",
            fg="#14213D",
            font=("Arial", 10, "bold"),
            width=15
        ).pack(pady=8)

    except Exception as error:
        messagebox.showerror("Report Error", str(error))


# CREATE PROFESSIONAL PDF

def download_pdf(print_after=False):
    if not current_bill_details:
        messagebox.showwarning("No Bill", "Please generate a bill first.")
        return

    try:
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")

        if not os.path.isdir(desktop):
            desktop = os.path.expanduser("~")

        bill_id = current_bill_details["bill_id"]
        pdf_path = os.path.join(desktop, f"Customer_Bill_{bill_id}.pdf")

        pdf = SimpleDocTemplate(
            pdf_path,
            pagesize=A4,
            rightMargin=20 * mm,
            leftMargin=20 * mm,
            topMargin=18 * mm,
            bottomMargin=18 * mm
        )

        styles = getSampleStyleSheet()

        company_style = ParagraphStyle(
            "Company",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=23,
            leading=28,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#14213D"),
            spaceAfter=5
        )

        subtitle_style = ParagraphStyle(
            "Subtitle",
            parent=styles["Normal"],
            fontSize=11,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#087E83"),
            spaceAfter=18
        )

        heading_style = ParagraphStyle(
            "SectionHeading",
            parent=styles["Heading2"],
            fontSize=12,
            textColor=colors.HexColor("#14213D"),
            spaceBefore=12,
            spaceAfter=8
        )

        normal_style = ParagraphStyle(
            "NormalCustom",
            parent=styles["Normal"],
            fontSize=10,
            leading=16
        )

        story = [
            Paragraph("LOVELY TELECOM", company_style),
            Paragraph("CUSTOMER TAX INVOICE", subtitle_style),
            Spacer(1, 5)
        ]

        details = [[
            Paragraph("<b>Bill ID</b>", normal_style),
            str(bill_id),
            Paragraph("<b>Date &amp; Time</b>", normal_style),
            current_bill_details["date_time"]
        ]]

        details_table = Table(
            details,
            colWidths=[25 * mm, 35 * mm, 32 * mm, 55 * mm]
        )

        details_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#EAF0F6")),
            ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#14213D")),
            ("BOX", (0, 0), (-1, -1), 0.8, colors.HexColor("#087E83")),
            ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 10),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 10)
        ]))

        story.append(details_table)
        story.append(Paragraph("CUSTOMER DETAILS", heading_style))

        customer_table = Table(
            [
                ["Customer Name", current_bill_details["name"]],
                ["Mobile Number", current_bill_details["mobile"]]
            ],
            colWidths=[55 * mm, 105 * mm]
        )

        customer_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EAF0F6")),
            ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#14213D")),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 9),
            ("TOPPADDING", (0, 0), (-1, -1), 10),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 10)
        ]))

        story.append(customer_table)
        story.append(Paragraph("PLAN DETAILS", heading_style))

        plan_table = Table(
            [
                ["Description", "Details"],
                ["Selected Plan", f"Rs. {current_bill_details['plan']}"],
                ["Plan Benefits", current_bill_details["benefits"]]
            ],
            colWidths=[55 * mm, 105 * mm]
        )

        plan_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#14213D")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("BACKGROUND", (0, 1), (0, -1), colors.HexColor("#EAF0F6")),
            ("TEXTCOLOR", (0, 1), (-1, -1), colors.HexColor("#14213D")),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 9),
            ("TOPPADDING", (0, 0), (-1, -1), 11),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 11)
        ]))

        story.append(plan_table)
        story.append(Paragraph("BILL SUMMARY", heading_style))

        summary_table = Table(
            [
                ["Particulars", "Amount"],
                ["Plan Amount", f"Rs. {current_bill_details['plan']:.2f}"],
                ["GST (18%)", f"Rs. {current_bill_details['gst']:.2f}"],
                ["TOTAL AMOUNT", f"Rs. {current_bill_details['total']:.2f}"]
            ],
            colWidths=[100 * mm, 60 * mm]
        )

        summary_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#14213D")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("BACKGROUND", (0, 1), (-1, -2), colors.HexColor("#F1F5F9")),
            ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#087E83")),
            ("TEXTCOLOR", (0, -1), (-1, -1), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 11),
            ("ALIGN", (1, 0), (1, -1), "RIGHT"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("LEFTPADDING", (0, 0), (-1, -1), 12),
            ("RIGHTPADDING", (0, 0), (-1, -1), 12),
            ("TOPPADDING", (0, 0), (-1, -1), 12),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 12)
        ]))

        story.append(summary_table)
        story.append(Spacer(1, 35))

        thank_style = ParagraphStyle(
            "ThankYou",
            parent=styles["Normal"],
            fontSize=12,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#087E83"),
            fontName="Helvetica-Bold"
        )

        story.append(Paragraph("Thank you for choosing Lovely Telecom!", thank_style))
        story.append(Spacer(1, 8))

        story.append(
            Paragraph(
                "We appreciate your trust in our services.",
                ParagraphStyle(
                    "Footer",
                    parent=styles["Normal"],
                    fontSize=9,
                    alignment=TA_CENTER,
                    textColor=colors.grey
                )
            )
        )

        pdf.build(story)

        if print_after:
            if not hasattr(os, "startfile"):
                messagebox.showerror("Print Error", "Direct printing is supported here on Windows.")
                return

            try:
                os.startfile(pdf_path, "print")
                messagebox.showinfo(
                    "Print Request",
                    "Bill PDF has been sent to your default printer.\n\nCheck your printer for the print job."
                )
            except Exception as error:
                messagebox.showerror(
                    "Print Error",
                    "Could not send the bill to the printer.\n\n"
                    f"{error}\n\nYou can still open the PDF and print it manually."
                )
        else:
            messagebox.showinfo(
                "PDF Downloaded",
                "Professional bill PDF saved successfully!\n\n"
                f"Location:\n{pdf_path}"
            )

    except Exception as error:
        messagebox.showerror("PDF Error", str(error))


# PRINT BILL

def print_bill():
    if not current_bill_details:
        messagebox.showwarning("No Bill", "Please generate a bill first.")
        return

    download_pdf(print_after=True)


# CLEAR FIELDS

def clear_fields():
    global current_bill, bill_saved, current_bill_details

    name_entry.delete(0, tk.END)
    mobile_entry.delete(0, tk.END)

    plan_var.set("699")
    update_plan()

    result.config(state="normal")
    result.delete("1.0", tk.END)
    result.config(state="disabled")

    search_entry.delete(0, tk.END)

    search_result.config(state="normal")
    search_result.delete("1.0", tk.END)
    search_result.config(state="disabled")

    current_bill = ""
    current_bill_details = {}
    bill_saved = False


# MAIN HEADING

tk.Label(
    root,
    text="LOVELY TELECOM",
    font=("Arial", 22, "bold"),
    bg="#14213D",
    fg="white"
).pack(pady=(15, 3))

tk.Label(
    root,
    text="TELECOM CUSTOMER BILLING SYSTEM",
    font=("Arial", 11),
    bg="#14213D",
    fg="#FCA311"
).pack(pady=(0, 12))


# CUSTOMER NAME

tk.Label(
    root,
    text="Customer Name",
    bg="#14213D",
    fg="white",
    font=("Arial", 11)
).pack()

name_entry = tk.Entry(root, font=("Arial", 12), width=35)
name_entry.pack(pady=5)


# MOBILE NUMBER

tk.Label(
    root,
    text="Mobile Number",
    bg="#14213D",
    fg="white",
    font=("Arial", 11)
).pack()

mobile_entry = tk.Entry(root, font=("Arial", 12), width=35)
mobile_entry.pack(pady=5)


# PLAN SELECTION

tk.Label(
    root,
    text="Select Plan",
    bg="#14213D",
    fg="white",
    font=("Arial", 11)
).pack()

plan_var = tk.StringVar(value="699")

plan_dropdown = ttk.Combobox(
    root,
    textvariable=plan_var,
    values=["299", "499", "699", "999"],
    state="readonly",
    font=("Arial", 11),
    width=32
)

plan_dropdown.pack(pady=5)
plan_dropdown.bind("<<ComboboxSelected>>", update_plan)

benefits_label = tk.Label(
    root,
    text=get_benefits("699"),
    bg="#14213D",
    fg="#FCA311",
    font=("Arial", 10)
)
benefits_label.pack(pady=5)


# BILL DISPLAY

result = tk.Text(
    root,
    height=12,
    width=65,
    font=("Consolas", 10)
)
result.pack(pady=10)
result.config(state="disabled")


# BUTTONS

button_frame = tk.Frame(root, bg="#14213D")
button_frame.pack(pady=5)

tk.Button(
    button_frame,
    text="Generate Bill",
    command=generate_bill,
    bg="#087E83",
    fg="white",
    width=17,
    font=("Arial", 10, "bold")
).grid(row=0, column=0, padx=5, pady=5)

tk.Button(
    button_frame,
    text="Save Bill",
    command=save_bill,
    bg="#087E83",
    fg="white",
    width=17,
    font=("Arial", 10, "bold")
).grid(row=0, column=1, padx=5, pady=5)

tk.Button(
    button_frame,
    text="View Bill History",
    command=view_history,
    bg="#087E83",
    fg="white",
    width=17,
    font=("Arial", 10, "bold")
).grid(row=1, column=0, padx=5, pady=5)

tk.Button(
    button_frame,
    text="Download Bill PDF",
    command=download_pdf,
    bg="#FCA311",
    fg="#14213D",
    width=17,
    font=("Arial", 10, "bold")
).grid(row=1, column=1, padx=5, pady=5)

tk.Button(
    button_frame,
    text="Print Bill",
    command=print_bill,
    bg="#D9EAF7",
    fg="#14213D",
    width=17,
    font=("Arial", 10, "bold")
).grid(row=2, column=0, padx=5, pady=5)

tk.Button(
    button_frame,
    text="Clear Fields",
    command=clear_fields,
    bg="#E76F51",
    fg="white",
    width=17,
    font=("Arial", 10, "bold")
).grid(row=2, column=1, padx=5, pady=5)

tk.Button(
    button_frame,
    text="Monthly Sales Report",
    command=monthly_sales_report,
    bg="#FCA311",
    fg="#14213D",
    width=38,
    font=("Arial", 10, "bold")
).grid(row=3, column=0, columnspan=2, padx=5, pady=8)


# SEARCH SECTION

tk.Label(
    root,
    text="SEARCH BILL BY MOBILE NUMBER",
    font=("Arial", 12, "bold"),
    bg="#14213D",
    fg="white"
).pack(pady=10)

search_entry = tk.Entry(root, font=("Arial", 11), width=35)
search_entry.pack(pady=5)

tk.Button(
    root,
    text="Search Bill",
    command=search_bill,
    bg="#087E83",
    fg="white",
    width=20,
    font=("Arial", 10, "bold")
).pack(pady=5)

search_result = tk.Text(
    root,
    height=5,
    width=65,
    font=("Consolas", 9)
)
search_result.pack(pady=8)
search_result.config(state="disabled")


# START APPLICATION

root.mainloop()
