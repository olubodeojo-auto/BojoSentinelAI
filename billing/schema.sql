-- MatchSieve billing foundation (SQLite)
-- Additive schema only. Not applied automatically. Review and apply through the
-- application's migration process after the provider and account model are approved.

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS billing_orders (
  id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL,
  plan_code TEXT NOT NULL CHECK (plan_code IN ('access_1d','access_3d','access_7d','access_14d','access_30d')),
  provider TEXT NOT NULL,
  provider_checkout_id TEXT,
  provider_payment_id TEXT,
  amount_minor INTEGER NOT NULL CHECK (amount_minor > 0),
  currency TEXT NOT NULL DEFAULT 'USD',
  status TEXT NOT NULL CHECK (status IN ('created','pending','paid','failed','cancelled','refunded','disputed')),
  is_recurring INTEGER NOT NULL DEFAULT 0 CHECK (is_recurring IN (0,1)),
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  paid_at TEXT,
  metadata_json TEXT NOT NULL DEFAULT '{}'
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_billing_orders_provider_payment
  ON billing_orders(provider, provider_payment_id)
  WHERE provider_payment_id IS NOT NULL;

CREATE INDEX IF NOT EXISTS idx_billing_orders_user_created
  ON billing_orders(user_id, created_at DESC);

CREATE TABLE IF NOT EXISTS billing_subscriptions (
  id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL,
  plan_code TEXT NOT NULL CHECK (plan_code = 'access_30d'),
  provider TEXT NOT NULL,
  provider_subscription_id TEXT,
  status TEXT NOT NULL CHECK (status IN ('pending','active','past_due','cancel_at_period_end','cancelled','expired','unpaid')),
  current_period_start TEXT,
  current_period_end TEXT,
  cancel_at_period_end INTEGER NOT NULL DEFAULT 0 CHECK (cancel_at_period_end IN (0,1)),
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  cancelled_at TEXT,
  metadata_json TEXT NOT NULL DEFAULT '{}'
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_billing_subscriptions_provider_ref
  ON billing_subscriptions(provider, provider_subscription_id)
  WHERE provider_subscription_id IS NOT NULL;

CREATE INDEX IF NOT EXISTS idx_billing_subscriptions_user_status
  ON billing_subscriptions(user_id, status);

CREATE TABLE IF NOT EXISTS billing_entitlements (
  id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL,
  order_id TEXT REFERENCES billing_orders(id),
  subscription_id TEXT REFERENCES billing_subscriptions(id),
  plan_code TEXT NOT NULL CHECK (plan_code IN ('access_1d','access_3d','access_7d','access_14d','access_30d')),
  status TEXT NOT NULL CHECK (status IN ('active','expired','revoked')),
  starts_at TEXT NOT NULL,
  ends_at TEXT NOT NULL,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  CHECK (ends_at > starts_at),
  CHECK ((order_id IS NOT NULL) OR (subscription_id IS NOT NULL))
);

CREATE INDEX IF NOT EXISTS idx_billing_entitlements_user_window
  ON billing_entitlements(user_id, status, starts_at, ends_at);

CREATE TABLE IF NOT EXISTS billing_webhook_events (
  id TEXT PRIMARY KEY,
  provider TEXT NOT NULL,
  provider_event_id TEXT NOT NULL,
  event_type TEXT NOT NULL,
  received_at TEXT NOT NULL,
  processed_at TEXT,
  processing_status TEXT NOT NULL CHECK (processing_status IN ('received','processed','ignored','failed')),
  payload_json TEXT NOT NULL,
  error_message TEXT,
  UNIQUE(provider, provider_event_id)
);

CREATE INDEX IF NOT EXISTS idx_billing_webhook_events_status
  ON billing_webhook_events(processing_status, received_at);
