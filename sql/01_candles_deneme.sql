
SET TIME ZONE 'UTC';

CREATE TABLE candles_deneme (
    symbol       text           NOT NULL,
    timeframe    text           NOT NULL CHECK (timeframe IN ('1m','5m','15m','1h','4h','1d')),
    open_time    timestamptz    NOT NULL,
    open         numeric(20,8)  NOT NULL,
    high         numeric(20,8)  NOT NULL,
    low          numeric(20,8)  NOT NULL,
    close        numeric(20,8)  NOT NULL,
    volume       numeric(28,8)  NOT NULL,
    close_time   timestamptz    NOT NULL,
    trade_count  integer        NOT NULL DEFAULT 0,
    PRIMARY KEY (symbol, timeframe, open_time),
    CHECK (high >= low AND high >= open AND high >= close AND low <= open AND low <= close)
);

\d candles_deneme