# 📊 Executive BI Dashboard: Superstore Sales

An interactive business intelligence dashboard built with **Streamlit** and **Plotly**.
It helps an executive see, in one screen, how sales and profit are moving and where the company is losing money.

> Built for the *Business Intelligence & Data Mining* course (Assignment 3).

## 🔗 Live demo

**👉 [Open the dashboard](https://superstore-bi-rofida.streamlit.app)**

## 🖼️ Screenshots

![Dashboard overview](docs/dashboard.png)

## ✨ Features

- **3 sidebar filters** (Region, Category, Segment) plus an **order date range**, with a friendly warning when no data matches.
- **4 KPI cards** (Revenue, Profit, Profit Margin, Orders), each with a change vs. the previous period of the same length.
- **3 interactive Plotly charts**
  - *Trend:* monthly Revenue and Profit.
  - *Comparison:* Profit by Sub-Category (green = profit, red = loss).
  - *Relationship:* Discount vs Profit for every order line.
- **Automated insights** that rewrite themselves when the filters change (margin vs. target, biggest loss-making sub-category, effect of heavy discounts).
- **CSV download** of the filtered data.

## 🗂️ Dataset

[Superstore Dataset](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final) by Vivek Chowdhury on Kaggle.
9,994 order lines and 21 columns (orders from Jan 2014 to Dec 2017: dates, region, category, sales, quantity, discount, profit).

## 🛠️ Tech stack

Python · Streamlit · Pandas · Plotly

## 🚀 Run it locally

```bash
git clone https://github.com/rofidamahmoud890/superstore-bi-dashboard.git
cd bidm-bi-app

python -m venv .venv
.venv\Scripts\Activate.ps1        # Windows PowerShell
pip install -r requirements.txt

streamlit run app.py
```

## 📁 Project structure

```
bidm-bi-app/
├── app.py                  # the dashboard
├── data/
│   └── superstore.csv      # dataset
├── .streamlit/
│   └── config.toml         # custom theme
├── docs/
│   └── dashboard.png       # screenshot used in this README
├── requirements.txt
├── .gitignore
└── README.md
```

## 💡 Business recommendations

The figures below come from the dashboard's default view (the year 2017).

1. **Stop discounts of 40% or more.**
   Those 376 order lines lost **$43,210** (a margin of -59.7%), while order lines with no discount earned a 29.9% margin and 20-39% discounts still earned 10.1%. Capping discounts at 40% would remove the biggest source of losses without touching the healthy ones.

2. **Fix the Tables sub-category.**
   Tables lost **$8,141** on $60.9K of sales (a margin of -13.4%), and $9,164 of the loss comes from lines with discounts above 40%. Re-price Tables or stop deep discounts on them. Machines (-$2,869) and Supplies (-$955) deserve the same review.

3. **Close the margin gap in Central and South.**
   Their margins are **5.1%** and **7.2%**, against 15.6% in East and 17.5% in West. Order lines with discounts of 20% or more lost $15,584 in Central and $8,149 in South, while West made $10,509 on the same kind of discounts. Apply discount limits in these two regions and copy what West does. At the same time, push the high-margin products (Copiers at 39.8% and Paper at 43.5% margin).

## 👩‍💻 Author

 Rofida Mahmoud
