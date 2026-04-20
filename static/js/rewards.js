/**
 * SwachhaCity Rewards Engine
 * Handles balance sync, redemption, and transaction history
 */

document.addEventListener('DOMContentLoaded', () => {
    fetchRewardsData();
});

async function fetchRewardsData() {
    try {
        const response = await fetch('/api/user/rewards');
        const data = await response.json();

        if (data.success) {
            updateBalance(data.points);
            renderTransactions(data.transactions);
        }
    } catch (error) {
        console.error("Failed to sync rewards ledger:", error);
    }
}

function updateBalance(targetPoints) {
    const balanceEl = document.getElementById('coin-balance');
    const startPoints = parseInt(balanceEl.innerText) || 0;
    
    gsap.to({ value: startPoints }, {
        value: targetPoints,
        duration: 2,
        ease: "power2.out",
        onUpdate: function() {
            balanceEl.innerText = Math.floor(this.targets()[0].value);
        }
    });
}

function renderTransactions(transactions) {
    const listEl = document.getElementById('transaction-list');
    
    if (transactions.length === 0) {
        listEl.innerHTML = `
            <div class="flex flex-col items-center justify-center h-full opacity-40 py-20 translate-y-10">
                <div class="text-4xl mb-4">📜</div>
                <p class="text-xs uppercase font-black tracking-widest text-center">No Ledger Entries Found<br><span class="opacity-50">Earn SC by reporting waste</span></p>
            </div>
        `;
        return;
    }

    listEl.innerHTML = transactions.map(tx => {
        const isEarn = tx.type === 'earn';
        const date = new Date(tx.timestamp).toLocaleDateString('en-IN', {
            day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit'
        });
        
        return `
            <div class="flex gap-6 items-start border-l-2 ${isEarn ? 'border-sw-highlight/20' : 'border-red-500/20'} pl-6 relative group">
                <div class="absolute -left-[9px] top-0 w-4 h-4 ${isEarn ? 'bg-sw-highlight' : 'bg-red-500'} rounded-full shadow-[0_0_10px_rgba(0,0,0,0.5)]"></div>
                <div class="flex-1">
                    <p class="text-[10px] font-black opacity-40 uppercase tracking-widest mb-1">${date}</p>
                    <div class="flex justify-between items-start">
                        <div>
                            <h5 class="font-bold text-sw-mint">${formatAction(tx.action)}</h5>
                        </div>
                        <span class="font-black ${isEarn ? 'text-sw-highlight' : 'text-red-400'}">
                            ${isEarn ? '+' : '-'}${tx.amount}
                        </span>
                    </div>
                </div>
            </div>
        `;
    }).join('');
}

function formatAction(action) {
    const map = {
        'drive_joined': 'Community Drive Participation',
        'report_verified': 'Verified Waste Intelligence',
        'redeemed_compost_kit': 'Redeemed: Home Composting Kit',
        'redeemed_bus_pass': 'Redeemed: PMPML Monthly Pass',
        'redeemed_tree_order': 'Redeemed: Vetal Hill Tree Legacy'
    };
    return map[action] || action.replace(/_/g, ' ');
}

async function redeemItem(itemId, cost) {
    const confirmRedeem = confirm(`Redeem this item for ${cost} Swachh-Coins?`);
    if (!confirmRedeem) return;

    try {
        const response = await fetch('/api/redeem', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ item_id: itemId, cost: cost })
        });

        const data = await response.json();
        if (data.success) {
            alert("Success! Your reward has been logged in the ledger.");
            fetchRewardsData(); // Refresh balance and history
        } else {
            alert(data.message);
        }
    } catch (error) {
        console.error("Redemption failed:", error);
    }
}
