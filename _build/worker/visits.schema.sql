-- dj-visits (T-73, Dec 12, 2026): paste into the D1 console of the dj_visits database once, then Execute.
CREATE TABLE events (id INTEGER PRIMARY KEY, ts INTEGER NOT NULL, visitor TEXT NOT NULL, visit TEXT NOT NULL, visit_no INTEGER, seq INTEGER, page TEXT, type TEXT NOT NULL, name TEXT, value TEXT, ref TEXT, utm TEXT, landing TEXT, returning INTEGER, band TEXT, browser TEXT, os TEXT, country TEXT, region TEXT, extras TEXT);
CREATE INDEX events_ts ON events(ts);
