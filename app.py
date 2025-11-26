"""
Cardano DEX Analytics Backend - Proof of Concept
FastAPI application with mock data for Catalyst proposal demonstration.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
from datetime import datetime, timedelta
from pydantic import BaseModel
import random

app = FastAPI(
    title="Cardano DEX Analytics API",
    description="Proof of Concept backend for Cardano DEX analytics",
    version="0.1.0"
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Pydantic Models
class Token(BaseModel):
    symbol: str
    name: str
    address: str
    decimals: int
    current_price: float
    price_change_24h: float


class Pool(BaseModel):
    pool_id: str
    token_a: str
    token_b: str
    liquidity_usd: float
    volume_24h: float
    fee_rate: float
    apy: float


class Trade(BaseModel):
    tx_hash: str
    pool_id: str
    timestamp: datetime
    token_in: str
    token_out: str
    amount_in: float
    amount_out: float
    trader: str


class VolumeStats(BaseModel):
    total_volume_24h: float
    total_volume_7d: float
    total_volume_30d: float
    total_liquidity: float
    active_pools: int
    total_trades_24h: int


# Mock Data Generators
def generate_mock_tokens() -> List[Token]:
    """Generate mock token data"""
    tokens_data = [
        {"symbol": "ADA", "name": "Cardano", "address": "asset1...", "decimals": 6, "base_price": 0.50},
        {"symbol": "USDT", "name": "Tether", "address": "asset2...", "decimals": 6, "base_price": 1.00},
        {"symbol": "USDC", "name": "USD Coin", "address": "asset3...", "decimals": 6, "base_price": 1.00},
        {"symbol": "MELD", "name": "MELD", "address": "asset4...", "decimals": 6, "base_price": 0.10},
        {"symbol": "MIN", "name": "MinSwap", "address": "asset5...", "decimals": 6, "base_price": 0.05},
    ]
    
    tokens = []
    for token_data in tokens_data:
        price_variation = random.uniform(-0.05, 0.05)
        current_price = token_data["base_price"] * (1 + price_variation)
        tokens.append(Token(
            symbol=token_data["symbol"],
            name=token_data["name"],
            address=token_data["address"],
            decimals=token_data["decimals"],
            current_price=round(current_price, 4),
            price_change_24h=round(price_variation * 100, 2)
        ))
    return tokens


def generate_mock_pools() -> List[Pool]:
    """Generate mock pool data"""
    pools = []
    pool_pairs = [
        ("ADA", "USDT"),
        ("ADA", "USDC"),
        ("ADA", "MELD"),
        ("USDT", "USDC"),
        ("MELD", "MIN"),
    ]
    
    for i, (token_a, token_b) in enumerate(pool_pairs, 1):
        pools.append(Pool(
            pool_id=f"pool_{i:03d}",
            token_a=token_a,
            token_b=token_b,
            liquidity_usd=round(random.uniform(100000, 5000000), 2),
            volume_24h=round(random.uniform(50000, 1000000), 2),
            fee_rate=round(random.uniform(0.1, 0.5), 2),
            apy=round(random.uniform(5.0, 50.0), 2)
        ))
    return pools


def generate_mock_trades(limit: int = 10) -> List[Trade]:
    """Generate mock trade history"""
    trades = []
    tokens = ["ADA", "USDT", "USDC", "MELD", "MIN"]
    base_time = datetime.now() - timedelta(days=1)
    
    for i in range(limit):
        token_in = random.choice(tokens)
        token_out = random.choice([t for t in tokens if t != token_in])
        
        trades.append(Trade(
            tx_hash=f"0x{''.join(random.choices('0123456789abcdef', k=64))}",
            pool_id=f"pool_{random.randint(1, 5):03d}",
            timestamp=base_time - timedelta(minutes=random.randint(0, 1440)),
            token_in=token_in,
            token_out=token_out,
            amount_in=round(random.uniform(100, 10000), 2),
            amount_out=round(random.uniform(100, 10000), 2),
            trader=f"addr1{''.join(random.choices('qwertyuiopasdfghjklzxcvbnm1234567890', k=40))}"
        ))
    
    return sorted(trades, key=lambda x: x.timestamp, reverse=True)


# API Endpoints
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Cardano DEX Analytics API - Proof of Concept",
        "version": "0.1.0",
        "status": "operational"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


@app.get("/tokens", response_model=List[Token])
async def get_tokens():
    """Get all supported tokens with current prices"""
    return generate_mock_tokens()


@app.get("/tokens/{symbol}", response_model=Token)
async def get_token(symbol: str):
    """Get specific token information"""
    tokens = generate_mock_tokens()
    token = next((t for t in tokens if t.symbol.upper() == symbol.upper()), None)
    if not token:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail=f"Token {symbol} not found")
    return token


@app.get("/pools", response_model=List[Pool])
async def get_pools():
    """Get all liquidity pools"""
    return generate_mock_pools()


@app.get("/pools/{pool_id}", response_model=Pool)
async def get_pool(pool_id: str):
    """Get specific pool information"""
    pools = generate_mock_pools()
    pool = next((p for p in pools if p.pool_id == pool_id), None)
    if not pool:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail=f"Pool {pool_id} not found")
    return pool


@app.get("/trades", response_model=List[Trade])
async def get_trades(limit: int = 10, pool_id: Optional[str] = None):
    """Get recent trades, optionally filtered by pool"""
    trades = generate_mock_trades(limit=limit)
    if pool_id:
        trades = [t for t in trades if t.pool_id == pool_id]
    return trades[:limit]


@app.get("/stats", response_model=VolumeStats)
async def get_stats():
    """Get aggregate DEX statistics"""
    pools = generate_mock_pools()
    trades = generate_mock_trades(limit=100)
    
    total_liquidity = sum(p.liquidity_usd for p in pools)
    total_volume_24h = sum(p.volume_24h for p in pools)
    total_volume_7d = total_volume_24h * random.uniform(6, 8)
    total_volume_30d = total_volume_24h * random.uniform(25, 35)
    
    # Count trades in last 24h
    cutoff = datetime.now() - timedelta(hours=24)
    trades_24h = [t for t in trades if t.timestamp >= cutoff]
    
    return VolumeStats(
        total_volume_24h=round(total_volume_24h, 2),
        total_volume_7d=round(total_volume_7d, 2),
        total_volume_30d=round(total_volume_30d, 2),
        total_liquidity=round(total_liquidity, 2),
        active_pools=len(pools),
        total_trades_24h=len(trades_24h)
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

