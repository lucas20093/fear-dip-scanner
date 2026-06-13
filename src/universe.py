"""
Stock universe — full S&P 500 organized by GICS sector.
Last updated: June 2026. Composition changes quarterly; update as needed.
"""

UNIVERSE = {
    "Information Technology": [
        "AAPL", "MSFT", "NVDA", "AVGO", "ORCL", "ADBE", "CRM", "NOW", "INTU", "PANW",
        "AMD", "QCOM", "TXN", "AMAT", "LRCX", "KLAC", "MU", "ADI", "MCHP", "SNPS",
        "CDNS", "MPWR", "TER", "SWKS", "QRVO", "ON", "ENTG",
        "APH", "TEL", "GLW", "HPQ", "HPE", "WDC", "STX", "NTAP", "KEYS", "CDW",
        "ACN", "IBM", "IT", "CTSH", "EPAM",
        "CRWD", "FTNT", "GEN", "GDDY", "AKAM", "VRSN",
        "ROP", "ANSS", "ZBRA", "JNPR", "FFIV", "PTC", "TRMB", "SMCI", "ENPH", "FSLR",
    ],
    "Health Care": [
        "LLY", "UNH", "JNJ", "ABBV", "MRK", "PFE", "BMY", "AMGN", "GILD", "VRTX",
        "REGN", "BIIB", "MRNA",
        "TMO", "ABT", "DHR", "ISRG", "SYK", "MDT", "EW", "BSX", "RMD", "BDX",
        "BAX", "ZBH", "COO", "ALGN", "HOLX", "DXCM", "PODD", "IDXX",
        "HUM", "CI", "CVS", "MCK", "ABC", "CAH", "HCA", "MOH", "GEHC",
        "IQV", "MTD", "CRL", "WAT", "A", "TECH", "RVTY", "STE", "INCY", "VTRS",
        "CTLT", "HSIC", "SOLV",
    ],
    "Financials": [
        "JPM", "BAC", "WFC", "C", "GS", "MS", "USB", "PNC", "TFC", "COF",
        "AXP", "DFS", "SYF", "FITB", "KEY", "RF", "CFG", "HBAN", "MTB", "CMA",
        "ZION", "BK", "STT", "NTRS",
        "BRK-B", "CB", "PGR", "MET", "PRU", "AFL", "ALL", "TRV", "HIG", "AIG",
        "MMC", "AON", "WTW", "WRB", "L", "EG", "CINF", "GL", "RJF",
        "BLK", "SCHW", "AMP", "IVZ", "BEN", "TROW",
        "SPGI", "MCO", "ICE", "CME", "MSCI", "NDAQ", "FIS", "FISV", "GPN",
    ],
    "Consumer Discretionary": [
        "AMZN", "HD", "TGT", "LOW", "TJX", "ROST", "EBAY", "ETSY", "BBY",
        "ULTA", "W", "RH", "DG", "DLTR",
        "MCD", "SBUX", "CMG", "YUM", "DPZ", "DRI", "QSR",
        "BKNG", "ABNB", "MAR", "HLT", "EXPE", "RCL", "CCL", "NCLH",
        "LVS", "MGM", "WYNN", "CZR", "DKNG",
        "TSLA", "F", "GM", "APTV",
        "DHI", "LEN", "PHM", "NVR", "TOL",
        "GPC", "AZO", "ORLY", "AAP", "KMX", "AN", "PAG",
        "NKE", "VFC", "HAS", "MAT", "POOL",
    ],
    "Communication Services": [
        "META", "GOOGL", "GOOG", "NFLX", "PINS", "MTCH",
        "T", "VZ", "TMUS", "CHTR", "CMCSA",
        "DIS", "WBD", "PARA", "FOXA", "FOX", "LYV", "NWSA", "NWS",
        "OMC", "IPG",
        "EA", "TTWO",
    ],
    "Industrials": [
        "RTX", "LMT", "GD", "NOC", "BA", "HII", "LHX", "TDG", "HEI",
        "GE", "HON", "MMM", "ITW", "EMR", "ETN", "PH", "ROK", "IR", "XYL",
        "CARR", "OTIS", "TT", "LII",
        "GWW", "FAST", "EXPD", "CHRW", "JBHT", "ODFL", "SAIA",
        "UPS", "FDX", "UNP", "NSC", "CSX",
        "LUV", "DAL", "UAL", "AAL", "ALK",
        "CAT", "DE", "PCAR", "CMI", "WAB", "GNRC",
        "CPRT", "RSG", "WM", "WCN",
        "LDOS", "SAIC", "BAH",
        "ADP", "PAYX",
    ],
    "Consumer Staples": [
        "PG", "CL", "KMB", "CHD", "CLX", "EL",
        "KO", "PEP", "MDLZ", "KHC", "MO", "PM", "MNST", "STZ",
        "BF-B", "TAP", "CPB", "CAG", "SJM", "HRL", "K", "GIS", "HSY", "MKC",
        "WMT", "COST", "KR", "SYY", "ADM",
    ],
    "Energy": [
        "XOM", "CVX", "COP", "EOG", "OXY", "DVN", "APA", "MRO", "HES", "FANG",
        "MPC", "VLO", "PSX",
        "SLB", "HAL", "BKR",
        "OKE", "WMB", "KMI", "LNG", "TRGP", "EQT", "CTRA",
    ],
    "Materials": [
        "LIN", "APD", "SHW", "ECL", "DD", "DOW", "LYB", "EMN", "CE",
        "IFF", "RPM", "PPG", "FMC", "ALB", "CTVA", "CF", "MOS",
        "FCX", "NEM", "NUE", "STLD", "RS",
        "VMC", "MLM",
        "PKG", "IP", "AVY", "SEE", "BALL", "WRK",
    ],
    "Real Estate": [
        "AMT", "CCI", "SBAC",
        "PLD", "EXR", "IRM",
        "EQIX", "DLR",
        "WELL",
        "SPG", "O", "NNN", "KIM", "REG", "FRT", "WPC",
        "AVB", "EQR", "MAA", "UDR", "CPT",
        "BXP", "VNO",
        "HST",
        "PSA", "VICI", "GLPI", "SUI", "ELS",
    ],
    "Utilities": [
        "NEE", "DUK", "SO", "D", "AEP", "SRE", "EXC", "XEL", "WEC", "ES",
        "DTE", "ETR", "FE", "PPL", "CMS", "NI", "PNW", "LNT", "EVRG",
        "CNP", "NRG", "AES", "ATO", "UGI", "AEE", "AWK", "EIX", "PCG",
    ],
}

WATCHLIST = [ticker for tickers in UNIVERSE.values() for ticker in tickers]

TICKER_SECTOR = {
    ticker: sector
    for sector, tickers in UNIVERSE.items()
    for ticker in tickers
}
