
import React, { useEffect, useState } from "react";
import "./App.css";

import {
  LayoutDashboard,
  Layers,
  Users,
  TrendingUp,
  BrainCircuit,
  RefreshCw,
  ShoppingBag,
  Globe,
  Activity,
  Sparkles
} from "lucide-react";

import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell
} from "recharts";

const API = "http://localhost:8000";

const COLORS = ["#9665f5", "#08c4d8", "#f4ad55", "#48c99a"];

const money = v =>
  "£" + Number(v || 0).toLocaleString("en-GB", {
    maximumFractionDigits: 0
  });

const fmt = v =>
  Number(v || 0).toLocaleString("en-GB");

const arr = v =>
  Array.isArray(v)
    ? v
    : (v?.items || v?.data || v?.customers || []);

export default function App() {
  const [page, setPage] = useState("Overview");

  const [overview, setOverview] = useState({});
  const [segments, setSegments] = useState([]);
  const [customers, setCustomers] = useState([]);
  const [monthly, setMonthly] = useState([]);
  const [countries, setCountries] = useState([]);
  const [metrics, setMetrics] = useState({});

  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // Load dashboard data from FastAPI
  async function loadData() {
    setLoading(true);
    setError("");

    try {
      const urls = [
        "/api/overview",
        "/api/segments",
        "/api/customers?limit=100",
        "/api/sales/monthly",
        "/api/sales/countries",
        "/api/model/metrics"
      ];

      const data = await Promise.all(
        urls.map(async url => {
          const response = await fetch(API + url);

          if (!response.ok) {
            throw new Error(url + " returned " + response.status);
          }

          return response.json();
        })
      );

      setOverview(data[0] || {});
      setSegments(arr(data[1]));
      setCustomers(arr(data[2]));
      setMonthly(arr(data[3]));
      setCountries(arr(data[4]));
      setMetrics(data[5] || {});

    } catch (e) {
      setError(
        "Unable to connect to the analytics API. Check that the backend is running on port 8000. " +
        e.message
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadData();
  }, []);

  // Read values safely from different API field names
  const value = (obj, keys, fallback = 0) => {
    for (const key of keys) {
      if (obj?.[key] !== undefined && obj?.[key] !== null) {
        return obj[key];
      }
    }

    return fallback;
  };

  // Sidebar navigation
  const menu = [
    {
      name: "Overview",
      icon: LayoutDashboard,
      group: "WORKSPACE"
    },
    {
      name: "Segments",
      icon: Layers
    },
    {
      name: "Customers",
      icon: Users
    },
    {
      name: "Sales Intelligence",
      icon: TrendingUp
    },
    {
      name: "ML Insights",
      icon: BrainCircuit
    }
  ];

  // Customer search
  const customerRows = customers.filter(customer =>
    String(
      value(customer, ["CustomerID", "customer_id", "id"], "")
    )
      .toLowerCase()
      .includes(search.toLowerCase())
  );

  // Dashboard KPI cards
  const kpis = [
    {
      label: "Total Revenue",
      value: money(
        value(overview, [
          "total_revenue",
          "revenue",
          "total_sales"
        ])
      ),
      note: "Processed sales revenue",
      icon: ShoppingBag,
      color: "purple"
    },
    {
      label: "Total Customers",
      value: fmt(
        value(overview, [
          "total_customers",
          "customers",
          "customer_count"
        ])
      ),
      note: "Unique customer profiles",
      icon: Users,
      color: "cyan"
    },
    {
      label: "Total Orders",
      value: fmt(
        value(overview, [
          "total_orders",
          "orders",
          "invoice_count"
        ])
      ),
      note: "Distinct invoices",
      icon: Activity,
      color: "orange"
    },
    {
      label: "Products",
      value: fmt(
        value(overview, [
          "total_products",
          "products",
          "product_count"
        ])
      ),
      note: "Unique products sold",
      icon: Globe,
      color: "green"
    }
  ];

  // FIXED: Map backend Month to frontend month
  const revenueData = monthly.map(item => ({
    ...item,

    month: value(
      item,
      ["Month", "month", "InvoiceMonth"],
      "Unknown"
    ),

    revenue: Number(
      value(
        item,
        [
          "revenue",
          "Revenue",
          "total_revenue",
          "TotalAmount"
        ],
        0
      )
    )
  }));

  // Country revenue data
  const countryData = countries
    .map(item => ({
      name: value(
        item,
        ["Country", "country"],
        "Unknown"
      ),

      revenue: Number(
        value(
          item,
          [
            "revenue",
            "Revenue",
            "total_revenue",
            "TotalAmount"
          ],
          0
        )
      )
    }))
    .sort((a, b) => b.revenue - a.revenue)
    .slice(0, 10);

  // Customer segment distribution
  const segmentData = segments.map((segment, index) => ({
    name:
      segment.segment_name ||
      "Cluster " + segment.Cluster,

    value: Number(segment.customers || 0),

    color: COLORS[index % COLORS.length]
  }));

  const totalCustomers = Number(
    value(
      overview,
      [
        "total_customers",
        "customers",
        "customer_count"
      ],
      customers.length
    )
  );

  // Best clustering model
  const bestModel = (
    Array.isArray(metrics) ? metrics : []
  ).reduce((best, row) => {
    return Number(
      row["Silhouette Score"] ??
      row.silhouette_score ??
      0
    ) >
    Number(
      best?.["Silhouette Score"] ??
      best?.silhouette_score ??
      0
    )
      ? row
      : best;
  }, null);

  const bestScore = Number(
    bestModel?.["Silhouette Score"] ??
    bestModel?.silhouette_score ??
    overview.best_silhouette_score ??
    0
  );

  // Reusable KPI card
  function MetricCard({ item }) {
    const Icon = item.icon;

    return (
      <div className="metric-card">
        <div className="metric-heading">
          {item.label}

          <span className={"metric-icon " + item.color}>
            <Icon size={18} />
          </span>
        </div>

        <div className="metric-number">
          {item.value}
        </div>

        <div className="metric-note">
          {item.note}
        </div>
      </div>
    );
  }

  // Reusable chart tooltip
  function ChartTooltip({ active, payload, label }) {
    if (!active || !payload?.length) {
      return null;
    }

    return (
      <div className="chart-tooltip">
        <b>{label}</b>
        <div>{money(payload[0].value)}</div>
      </div>
    );
  }

  // OVERVIEW PAGE
  function Overview() {
    return (
      <>
        <div className="welcome">
          <div>
            <h1>
              Good insights start <span>here.</span>
            </h1>

            <p>
              Your retail performance, customer behaviour and
              segmentation intelligence in one place.
            </p>
          </div>

          <button
            className="refresh-button"
            onClick={loadData}
          >
            <RefreshCw size={14} />
            Refresh data
          </button>
        </div>

        <div className="metric-grid">
          {kpis.map(k => (
            <MetricCard
              key={k.label}
              item={k}
            />
          ))}
        </div>

        <div className="chart-grid">

          {/* Monthly revenue chart */}
          <section className="dash-card revenue-card">
            <div className="card-heading">
              <div>
                <h3>Revenue performance</h3>
                <p>Monthly revenue across the dataset</p>
              </div>

              <span className="chart-tag">
                MONTHLY
              </span>
            </div>

            <div className="chart-area">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart
                  data={revenueData}
                  margin={{
                    top: 10,
                    right: 8,
                    left: 0,
                    bottom: 0
                  }}
                >
                  <defs>
                    <linearGradient
                      id="revenueFill"
                      x1="0"
                      y1="0"
                      x2="0"
                      y2="1"
                    >
                      <stop
                        offset="0%"
                        stopColor="#9665f5"
                        stopOpacity={0.32}
                      />

                      <stop
                        offset="100%"
                        stopColor="#9665f5"
                        stopOpacity={0.01}
                      />
                    </linearGradient>
                  </defs>

                  <CartesianGrid
                    stroke="#25283a"
                    strokeDasharray="3 4"
                    vertical={false}
                  />

                  <XAxis
                    dataKey="month"
                    tick={{
                      fill: "#737c99",
                      fontSize: 10
                    }}
                    axisLine={false}
                    tickLine={false}
                  />

                  <YAxis
                    tick={{
                      fill: "#737c99",
                      fontSize: 10
                    }}
                    axisLine={false}
                    tickLine={false}
                    tickFormatter={v =>
                      "£" + (v / 1000).toFixed(0) + "k"
                    }
                  />

                  <Tooltip content={<ChartTooltip />} />

                  <Area
                    type="monotone"
                    dataKey="revenue"
                    stroke="#a47aff"
                    strokeWidth={2.5}
                    fill="url(#revenueFill)"
                    activeDot={{
                      r: 5,
                      fill: "#b99aff"
                    }}
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </section>

          {/* Customer segment donut chart */}
          <section className="dash-card segment-chart-card">
            <div className="card-heading">
              <div>
                <h3>Customer segments</h3>
                <p>Distribution by cluster</p>
              </div>

              <span className="chart-tag">
                K-MEANS
              </span>
            </div>

            <div className="donut-wrap">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={segmentData}
                    dataKey="value"
                    nameKey="name"
                    innerRadius="62%"
                    outerRadius="83%"
                    paddingAngle={2}
                    stroke="none"
                  >
                    {segmentData.map((segment, index) => (
                      <Cell
                        key={index}
                        fill={segment.color}
                      />
                    ))}
                  </Pie>

                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>

              <div className="donut-center">
                <strong>{fmt(totalCustomers)}</strong>
                <small>CUSTOMERS</small>
              </div>
            </div>

            <div className="legend">
              {segmentData.map((segment, index) => (
                <div key={index}>
                  <span>
                    <i
                      style={{
                        background: segment.color
                      }}
                    />
                    {segment.name}
                  </span>

                  <b>{fmt(segment.value)}</b>
                </div>
              ))}
            </div>
          </section>
        </div>

        <div className="bottom-grid">

          {/* Top markets */}
          <section className="dash-card markets-card">
            <div className="card-heading">
              <div>
                <h3>Top markets</h3>
                <p>Revenue by country</p>
              </div>

              <span className="chart-tag">
                TOP 10
              </span>
            </div>

            <div className="market-chart">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={countryData}
                  layout="vertical"
                  margin={{
                    left: 8,
                    right: 10,
                    top: 0,
                    bottom: 0
                  }}
                >
                  <CartesianGrid
                    stroke="#25283a"
                    strokeDasharray="3 4"
                    horizontal={false}
                  />

                  <XAxis
                    type="number"
                    hide
                  />

                  <YAxis
                    type="category"
                    dataKey="name"
                    width={95}
                    tick={{
                      fill: "#9aa3bc",
                      fontSize: 10
                    }}
                    axisLine={false}
                    tickLine={false}
                  />

                  <Tooltip content={<ChartTooltip />} />

                  <Bar
                    dataKey="revenue"
                    fill="#09b9d0"
                    radius={[0, 5, 5, 0]}
                    barSize={12}
                  />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </section>

          {/* Business indicators */}
          <section className="dash-card glance-card">
            <div className="card-heading">
              <div>
                <h3>At a glance</h3>
                <p>Key business indicators</p>
              </div>

              <Activity
                size={17}
                color="#a58aff"
              />
            </div>

            <div className="glance-row">
              <span>Average order value</span>

              <b>
                {money(
                  value(
                    overview,
                    ["average_order_value", "avg_order_value"],
                    Number(
                      value(
                        overview,
                        ["total_revenue", "revenue"],
                        0
                      )
                    ) /
                    Math.max(
                      1,
                      Number(
                        value(
                          overview,
                          ["total_orders", "orders"],
                          1
                        )
                      )
                    )
                  )
                )}
              </b>
            </div>

            <div className="glance-row">
              <span>Countries reached</span>

              <b>
                {fmt(
                  value(
                    overview,
                    ["total_countries", "countries"],
                    countries.length
                  )
                )}
              </b>
            </div>

            <div className="glance-row">
              <span>Active clusters</span>
              <b>{segments.length}</b>
            </div>

            <div className="glance-row">
              <span>Best silhouette score</span>
              <b>{bestScore.toFixed(4)}</b>
            </div>
          </section>
        </div>
      </>
    );
  }

  // SEGMENTS PAGE
  function Segments() {
    return (
      <>
        <div className="page-intro">
          <span className="eyebrow">
            MACHINE LEARNING / K-MEANS
          </span>

          <h1>
            Customer <span>segments</span>
          </h1>

          <p>
            Understand customer behaviour and discover
            actionable business opportunities.
          </p>
        </div>

        <div className="segment-grid">
          {segments.map((s, i) => (
            <section
              className="dash-card segment-detail"
              key={i}
            >
              <div
                className="segment-number"
                style={{
                  color: COLORS[i % COLORS.length]
                }}
              >
                0{s.Cluster ?? i}
              </div>

              <h3>
                {s.segment_name ||
                  "Customer Cluster " + s.Cluster}
              </h3>

              <p>
                {s.description ||
                  "Customer group identified through RFM analysis and K-Means clustering."}
              </p>

              {[
                ["Customers", fmt(s.customers)],
                [
                  "Customer share",
                  (s.customer_share ?? "—") + "%"
                ],
                [
                  "Average recency",
                  Number(s.recency || 0).toFixed(1) + " days"
                ],
                [
                  "Average frequency",
                  Number(s.frequency || 0).toFixed(2) + " orders"
                ],
                ["Average monetary", money(s.monetary)],
                ["Revenue", money(s.revenue)],
                [
                  "Revenue contribution",
                  (s.revenue_share ?? "—") + "%"
                ]
              ].map(([k, v]) => (
                <div
                  className="segment-stat"
                  key={k}
                >
                  <span>{k}</span>
                  <b>{v}</b>
                </div>
              ))}

              <div className="strategy">
                <b>Recommended strategy</b>

                <p>
                  {s.strategy ||
                    "Use personalized campaigns and targeted offers to strengthen customer relationships."}
                </p>
              </div>
            </section>
          ))}
        </div>
      </>
    );
  }

  // CUSTOMERS PAGE
  function Customers() {
    return (
      <section className="dash-card">
        <div className="card-heading">
          <div>
            <h3>Customer explorer</h3>
            <p>Explore customer-level RFM records</p>
          </div>

          <span className="chart-tag">
            {customerRows.length} RECORDS
          </span>
        </div>

        <input
          className="search-input"
          placeholder="Search Customer ID..."
          value={search}
          onChange={e => setSearch(e.target.value)}
        />

        <div className="table-scroll">
          <table>
            <thead>
              <tr>
                <th>Customer ID</th>
                <th>Cluster</th>
                <th>Recency</th>
                <th>Frequency</th>
                <th>Monetary</th>
              </tr>
            </thead>

            <tbody>
              {customerRows.map((c, i) => (
                <tr key={i}>
                  <td>
                    {value(
                      c,
                      ["CustomerID", "customer_id", "id"],
                      "—"
                    )}
                  </td>

                  <td>
                    <span className="table-pill">
                      {value(c, ["Cluster", "cluster"], "—")}
                    </span>
                  </td>

                  <td>
                    {value(c, ["Recency", "recency"], "—")}
                  </td>

                  <td>
                    {value(c, ["Frequency", "frequency"], "—")}
                  </td>

                  <td>
                    {money(
                      value(c, ["Monetary", "monetary"], 0)
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>

          {customerRows.length === 0 && (
            <p className="muted">
              No matching customer records.
            </p>
          )}
        </div>
      </section>
    );
  }

  // SALES INTELLIGENCE PAGE
  function Sales() {
    return (
      <div className="bottom-grid sales-grid">

        <section className="dash-card">
          <div className="card-heading">
            <div>
              <h3>Monthly revenue</h3>
              <p>Sales performance over time</p>
            </div>
          </div>

          <div className="chart-area">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={revenueData}>
                <CartesianGrid
                  stroke="#25283a"
                  strokeDasharray="3 4"
                />

                <XAxis
                  dataKey="month"
                  tick={{
                    fill: "#8993ad",
                    fontSize: 10
                  }}
                />

                <YAxis
                  tick={{
                    fill: "#8993ad",
                    fontSize: 10
                  }}
                />

                <Tooltip content={<ChartTooltip />} />

                <Area
                  dataKey="revenue"
                  stroke="#a47aff"
                  fill="#9665f5"
                  fillOpacity={0.2}
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className="dash-card">
          <div className="card-heading">
            <div>
              <h3>Country performance</h3>
              <p>Revenue by market</p>
            </div>
          </div>

          <div className="table-scroll">
            <table>
              <thead>
                <tr>
                  <th>Country</th>
                  <th>Revenue</th>
                </tr>
              </thead>

              <tbody>
                {countryData.map((c, i) => (
                  <tr key={i}>
                    <td>{c.name}</td>
                    <td>{money(c.revenue)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </div>
    );
  }

  // MACHINE LEARNING INSIGHTS PAGE
  function Insights() {
    return (
      <section className="dash-card">
        <div className="card-heading">
          <div>
            <h3>Machine learning model insights</h3>
            <p>K-Means clustering and RFM methodology</p>
          </div>

          <BrainCircuit color="#a58aff" />
        </div>

        <div className="metric-grid insight-grid">
          <MetricCard
            item={{
              label: "Number of clusters",
              value: fmt(segments.length),
              note: "Identified customer groups",
              icon: Layers,
              color: "purple"
            }}
          />

          <MetricCard
            item={{
              label: "Silhouette score",
              value: bestScore.toFixed(4),
              note: "Cluster separation measure",
              icon: BrainCircuit,
              color: "cyan"
            }}
          />

          <MetricCard
            item={{
              label: "Customers loaded",
              value: fmt(customers.length),
              note: "Customer records returned by API",
              icon: Users,
              color: "orange"
            }}
          />

          <MetricCard
            item={{
              label: "Algorithm",
              value: "K-Means",
              note: "RFM-based clustering",
              icon: Activity,
              color: "green"
            }}
          />
        </div>

        <h3>Methodology</h3>

        <p className="muted">
          Customer behaviour is represented using Recency,
          Frequency and Monetary values. The features are
          transformed and scaled before K-Means clustering.
          The silhouette score indicates how well-separated
          the clusters are; it is not a measure of predictive
          accuracy.
        </p>
      </section>
    );
  }

  // Page navigation mapping
  const pageMap = {
    "Overview": <Overview />,
    "Segments": <Segments />,
    "Customers": <Customers />,
    "Sales Intelligence": <Sales />,
    "ML Insights": <Insights />
  };

  // MAIN APPLICATION LAYOUT
  return (
    <div className="app-shell">

      <aside className="sidebar">

        <div className="brand">
          <div className="brand-mark">
            <Activity size={22} />
          </div>

          <div>
            <b>shopper spectrum</b>
            <small>RETAIL INTELLIGENCE</small>
          </div>
        </div>

        <div className="nav-caption">
          WORKSPACE
        </div>

        {menu.map(item => {
          const Icon = item.icon;

          return (
            <button
              key={item.name}
              onClick={() => setPage(item.name)}
              className={
                "nav-item " +
                (page === item.name ? "selected" : "")
              }
            >
              <Icon size={16} />

              <span>{item.name}</span>

              {page === item.name && <i />}
            </button>
          );
        })}

        <div className="sidebar-promo">
          <Sparkles size={17} />

          <b>Customer intelligence</b>

          <p>
            Turn retail transactions into actionable insights.
          </p>
        </div>

        <div className="sidebar-user">
          <div className="avatar">SS</div>

          <div>
            <b>Analytics workspace</b>
            <small>Retail intelligence</small>
          </div>
        </div>

      </aside>

      <main className="main-content">

        <header className="top-header">
          <div className="breadcrumb">
            Workspace / <b>{page}</b>
          </div>

          <div className="header-actions">
            <span className="live-dot">
              ● &nbsp;LIVE DATA
            </span>

            <button
              className="icon-button"
              onClick={loadData}
            >
              <RefreshCw size={16} />
            </button>

            <div className="avatar">SS</div>
          </div>
        </header>

        <div className="content-area">

          {error && (
            <div className="error-message">
              {error}
            </div>
          )}

          {loading ? (
            <div className="loading-state">
              Loading your customer intelligence dashboard...
            </div>
          ) : (
            pageMap[page]
          )}

          <footer>
            SHOPPER SPECTRUM &nbsp;·&nbsp;
            CUSTOMER SEGMENTATION & ANALYTICS
          </footer>

        </div>
      </main>

    </div>
  );
}
