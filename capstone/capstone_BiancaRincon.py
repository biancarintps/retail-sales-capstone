import pandas as pd

 
df = pd.read_csv("data/capstone_retail.csv")

print(df.shape)
print(df.head())
df.info()
print(df.isnull().sum())
print(df.describe())


# ---------------------------------------------------------------
# Observations: 
#
#1) Column names have spaces and capital letters
#   (Order Date, Product Category, Unit Price, Quantity Sold, Customer Segment)
#2) Order Date has 17 blank values
#3) Order Date has mixed formats. 4,947 dates are 10 characters
#   (YYYY-MM-DD) but others are written differently (ex. "January 13 2025")
#   or are junk (3-character entries like "TBD"). Dates typed as 03/14/2025 are also 10 characters
#4) Region has 134 blank values
#5) Quantity Sold has 107 blank values
#6) Quantity Sold has a max of 9999 (mean is about 9.6)
#   and a min of 0
#7) Unit Price is stored as text with a "$" (ex "$6.99"),
#   so Python can't do math on it
#8) Unit Price has negative values (ex "-$106.99" "-$393.99")
#9) 37 Duplicate rows
#10) Product Category has inconsistent capitalization (CLOTHING vs Clothing), extra spaces and misspellings
# ---------------------------------------------------------------------------



# Clean Data:
#----------------------------------------------------------------------------------
# Column names have spaces and capital letters so I made them
# lowercase with underscores so they are easier to type
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
print(df.columns.tolist())





# Unit Price is stored as text with "$" and commas
# Removed "$" and "," and converted it to numbers so I can do math.

df["unit_price"] = pd.to_numeric(
    df["unit_price"].str.replace("$", "", regex=False).str.replace(",", "", regex=False),
    errors="coerce"
)
print(df["unit_price"].describe())



# Product Category has different capitalization (CLOTHING vs Clothing) and extra spaces
#  I Removed extra spaces and made every category Title Case
#   so the same category is not counted as several different ones
df["product_category"] = df["product_category"].str.strip().str.title()
print(df["product_category"].value_counts())





# After I ran the code there were still to miss spellings for product 
# catagory ("electronix" and "Furnitu Re") 

df["product_category"] = df["product_category"].replace({
    "Electronix": "Electronics",
    "Furnitu Re": "Furniture"
})
print(df["product_category"].value_counts())





# Order Date has blanks and dates are written in different formats
#   (like "January 13 2025" and "03/14/2025") and "TBD"
# Most dates are already in YYYY-MM-DD so I looked  at the ones that 
# don't match that format first

odd_dates = df[~df["order_date"].str.match(r"^\d{4}-\d{2}-\d{2}$", na=True)]
print(odd_dates["order_date"].value_counts())



# Converted the column to real dates. Dates written in
#   other formats get converted and  "TBD" becomes blank (NaT)
df["order_date"] = pd.to_datetime(df["order_date"], format="mixed", errors="coerce")
print("Dates that are blank after converting:", df["order_date"].isna().sum())
print(df["order_date"].dtype)

# 41 rows have no usable Order Date after converting
# (17 were blank to begin with, and the rest were junk like "TBD")
# So I dropped these rows since they can't be placed on a trend chart (also
# they are less than 1% of the data) so dropping them won't change the results
rows_before = len(df)
df = df.dropna(subset=["order_date"])
print("Rows before:", rows_before, "| Rows after:", len(df))




# Region has 134 blank values
#  I Filled the blanks with "Unknown" so those sales stay in the
# revenue totals instead of being thrown away
df["region"] = df["region"].fillna("Unknown")
print(df["region"].value_counts())

# Quantity Sold has 107 blanks, some values of 0, and some values
#   of 9999 ( since the average is only about 9.6, meaning 9999 is a mistake)
# 
# I Dropped these rows since I can't guess the real quantity, and a sale
#   of 0 or 9999 items would make my revenue numbers wrong
print("Quantity Sold = 0:", (df["quantity_sold"] == 0).sum())
print("Quantity Sold = 9999:", (df["quantity_sold"] == 9999).sum())
rows_before = len(df)
df = df.dropna(subset=["quantity_sold"])
df = df[(df["quantity_sold"] > 0) & (df["quantity_sold"] != 9999)]
print("Rows before:", rows_before, "| Rows after:", len(df))
print(df["quantity_sold"].describe())




# Unit Price has negative values (like -106.99)
# The Retail dataset asks which products "keep coming back," so I
# treated negative prices as returns. I kept them and added an is_return
#   column so I can tell them apart from normal sales
df["is_return"] = df["unit_price"] < 0
print("Returns:", df["is_return"].sum())

# Added a revenue column (price x quantity). Returns have negative
#   revenue, so they subtract from the totals
df["revenue"] = df["unit_price"] * df["quantity_sold"]
print(df["revenue"].describe())

# The data may have exact duplicate rows
# Dropped them so the same sale is not counted twice
print("Duplicate rows:", df.duplicated().sum())
df = df.drop_duplicates()
print("Rows after removing duplicates:", len(df))


# I saved the cleaned data to a new file so the original raw CSV
# stays untouched and I can rerun my script if something goes wrong
df.to_csv("data/clean_retail.csv", index=False)
print("Saved clean data:", df.shape)
print(df.isnull().sum())



# --------------------------------------------------------
#Bussiness Quetions 

import matplotlib.pyplot as plt

# Q1) Which product categories bring in the most revenue?
# Added up revenue for each category (returns are negative so this is net revenue)
revenue_by_category = df.groupby("product_category")["revenue"].sum().sort_values(ascending=False)
print(revenue_by_category)

# Made a bar chart and saved it in the charts folder
revenue_by_category.plot(kind="bar", title="Net Revenue by Product Category")
plt.savefig("charts/q1_revenue_by_category.png")



# Q2) How does revenue change month to month in 2025?
# I grouped the orders by month and added up revenue for each month
df["month"] = df["order_date"].dt.strftime("%Y-%m")
revenue_by_month = df.groupby("month")["revenue"].sum()
print(revenue_by_month)

# Made a line chart and saved it in the charts folder
plt.figure()
revenue_by_month.plot(kind="line", title="Net Revenue by Month")
plt.savefig("charts/q2_revenue_by_month.png")


# Q3) Which region performs best and how much revenue is "Unknown"?
# Added up revenue for each region (the blanks I filled in earlier show as "Unknown")
revenue_by_region = df.groupby("region")["revenue"].sum().sort_values(ascending=False)
print(revenue_by_region)

# Made a bar chart and saved it in the charts folder
plt.figure()
revenue_by_region.plot(kind="bar", title="Net Revenue by Region")
plt.savefig("charts/q3_revenue_by_region.png")



# Q4) Which customer segment brings in the most revenue?
# Added up revenue for each customer segment
revenue_by_segment = df.groupby("customer_segment")["revenue"].sum().sort_values(ascending=False)
print(revenue_by_segment)

# Made a bar chart and saved it in the charts folder
plt.figure()
revenue_by_segment.plot(kind="bar", title="Net Revenue by Customer Segment")
plt.savefig("charts/q4_revenue_by_segment.png")







