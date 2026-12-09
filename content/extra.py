# Extra explanation lines, inserted before each script's last line, so every video runs about 90 to 120 seconds.
EXTRA = {
"Crypto Wallets Explained": [
  ("text:Address|Like an email for money", "Think of your address like an {email address}: people can send to it, but only you can open the inbox."),
  ("list:Write down the backup;Store it offline", "Every wallet also gives you a backup, called a seed phrase. We cover that in the next video.")],
"Your Seed Phrase": [
  ("seed", "The words come from a fixed list of {2048} words, so they are easy to write and hard to guess."),
  ("text:Guessing is impossible|2048^12 combinations", "Guessing a 12-word phrase is practically {impossible}. Stealing it is the real danger."),
  ("list:Fake wallet apps;Fake 'verify your wallet' sites;Screen-sharing scams", "Scammers use fake apps, fake verification sites, and screen sharing to {trick} you into revealing it."),
  ("lock", "Some people store a copy in {two} safe places, in case of fire or flood.")],
"The Bitcoin Halving": [
  ("mine", "Miners pay for machines and electricity, so the reward is how the network {pays for security}."),
  ("bars:Before=6.25,After=3.125", "After a halving, miners earn half as much new bitcoin for the same work, so the least efficient ones may {switch off}.")],
"Proof of Work vs Proof of Stake": [
  ("text:51% attack|Controlling most of the network", "Both systems are built to stop a {51 percent attack}, where one group controls most of the network."),
  ("stake", "On Ethereum, running a validator needs a deposit of {32 ETH}, but many people join through staking pools.")],
"Ethereum and Smart Contracts": [
  ("text:2015|Ethereum launches", "Ethereum went live in {2015}, proposed by programmer Vitalik Buterin."),
  ("contract", "For example, a contract can hold money for a sale and release it only when both sides {agree}."),
  ("text:Ether vs Ethereum|Coin vs network", "Ethereum is the network. {Ether}, or ETH, is the coin that runs on it."),
  ("list:Tokens;Stablecoins;Lending;Exchanges", "Many other coins, called tokens, are themselves just smart contracts on Ethereum.")],
"Gas Fees Explained": [
  ("formula:21,000 gas × 20 gwei = 0.00042 ETH", "For example: a simple transfer uses 21,000 gas. At 20 gwei, that is {0.00042 ether}."),
  ("text:Priority tip|Pay more, go first", "You can add a small {tip} to get included faster when the network is busy."),
  ("list:Wallet shows fee before you confirm;Compare before swapping", "Your wallet shows the estimated fee {before} you confirm, so always read it.")],
"What Are Stablecoins?": [
  ("compare:Fiat-backed;Cash and bonds in reserve;e.g. USDT, USDC|Crypto-backed;Other crypto as collateral;Over-collateralized", "Some are backed by {cash and bonds}. Others are backed by crypto locked as collateral."),
  ("warn:Algorithmic stablecoins have failed", "A few tried to hold the peg using only code and incentives. Some of those have {collapsed} completely."),
  ("tx:Sender>Receiver:Minutes, not days", "Stablecoins can move across borders in minutes, which is why they are popular for {payments}.")],
"Market Cap vs Price": [
  ("pie:Coin A=60,Coin B=25,Others=15", "Market cap also shows how {big} a project is compared with others."),
  ("text:Trading volume|How much changes hands", "Also check {trading volume}: how much of the coin actually trades each day."),
  ("warn:Low volume + big market cap = careful", "A big market cap with tiny volume can be a sign the price is easy to {move}.")],
"How to Read Candlestick Charts": [
  ("candles:one", "Every candle answers four questions: where it {opened}, where it {closed}, how high it went, and how low."),
  ("candles:up", "Put many candles together, and you can see the {trend}: rising, falling, or moving sideways.")],
"Support and Resistance": [
  ("candles:range", "When price moves between support and resistance for a while, traders call it a {range}."),
  ("text:Volume confirms|Breakouts with volume", "A breakout with high trading {volume} is usually taken more seriously than one with low volume."),
  ("list:Draw levels on daily chart;Mark round numbers;Watch reactions", "Round numbers, like 100 or 50,000, often act as levels because many orders sit there."),
  ("candles:breakout", "Many traders wait for price to {retest} the broken level before acting.")],
"Bull vs Bear Market": [
  ("text:20% rule|A common definition", "A common rule of thumb: a {20 percent} fall from the top is called a bear market, and a 20 percent rise from the bottom, a bull market."),
  ("line:cycle", "Markets move in {waves}: rises, pullbacks, crashes and recoveries."),
  ("gauge:20", "In bear markets, many people {give up}, and attention moves elsewhere."),
  ("list:Builders keep building;Prices are lower;Patience matters", "That is also when the quietest learning and building happens.")],
"Volatility and Risk": [
  ("line:volatile", "A coin that moves 5 percent in a day is calm for crypto. Some small coins move {50 percent} in hours."),
  ("text:Stop-loss|Exit at a set price", "Some traders use a {stop-loss}: an order that sells automatically if price falls to a chosen level.")],
"Dollar-Cost Averaging": [
  ("formula:Average cost = Total spent ÷ Coins bought", "Your {average cost} is the total you spent, divided by the coins you bought."),
  ("bars:Lump sum=100,DCA=100", "A one-time lump sum can do better in a strong uptrend. DCA trades some of that upside for {less regret}."),
  ("list:Automate it;Ignore daily noise", "Many exchanges let you {automate} DCA, so you do not have to remember.")],
"CEX vs DEX": [
  ("text:KYC|Identity checks", "Most regulated exchanges ask for {ID verification}, called KYC, before you can deposit."),
  ("formula:x × y = k", "Many DEXs use liquidity pools instead of order books. A {formula} sets the price based on what is in the pool."),
  ("compare:CEX fees;Trading fee;Withdrawal fee|DEX fees;Pool fee;Network gas", "Both charge fees: exchanges take trading fees, and DEX trades also pay network {gas}.")],
"Not Your Keys, Not Your Coins": [
  ("text:Proof of reserves|Do they hold it all?", "Some exchanges now publish {proof of reserves}, to show they hold customer funds."),
  ("wallet", "A hardware wallet keeps your keys {offline}, and signs transactions inside the device."),
  ("list:Withdrawal limits;Account freezes;Hacks", "Exchanges can also limit withdrawals or freeze accounts, for example during {investigations}."),
  ("lock", "Self-custody is not for everyone, but understanding it is {essential}.")],
"Top Crypto Scams": [
  ("warn:Pig butchering", "Another one: the long con. A friendly stranger builds trust for weeks, then pushes a {fake investment app}."),
  ("tx:You>Scammer:Gone", "They show fake profits, then ask for more and more money, and withdrawals never work."),
  ("list:Report to the platform;Report to police;Warn others", "If you are targeted, stop paying, {report} it, and warn others.")],
"Altcoins and Tokens": [
  ("bars:Bitcoin=50,Ethereum=17,Stablecoins=10,All others=23", "Even so, a small number of coins, led by Bitcoin and Ethereum, make up most of the total crypto market."),
  ("text:Memecoins|Value from hype", "{Memecoins} are tokens built mostly on jokes and community. Prices can soar and crash in days."),
  ("list:ERC-20 on Ethereum;SPL on Solana;BEP-20 on BNB Chain", "Tokens follow standards, like {ERC-20} on Ethereum, so wallets know how to handle them."),
  ("warn:Same name, different token", "Scammers copy famous names. Always check the {contract address} on the official site.")],
"DeFi in 90 Seconds": [
  ("formula:Interest = Borrowers pay → Lenders earn", "Lenders earn because borrowers {pay interest}, all handled by the contract."),
  ("text:TVL|Total value locked", "{TVL}, total value locked, measures how much money sits in a DeFi app.")],
"What Is an NFT?": [
  ("text:ERC-721|NFT standard", "On Ethereum, many NFTs follow a standard called {ERC-721}."),
  ("tx:Artist>Collector:NFT", "When an NFT is sold, the ownership record moves to the buyer's wallet, visible to everyone."),
  ("list:Event tickets;Game items;Certificates", "Beyond art, they can be used for {tickets}, game items, and certificates."),
  ("warn:Check the collection is official", "Fake copies of popular collections exist, so verify the {official} collection.")],
"Layer 2 Explained": [
  ("compare:Optimistic rollups;Assume valid;Challenge period|ZK rollups;Math proof;Fast finality", "There are two main types: {optimistic} rollups and {zero-knowledge} rollups."),
  ("text:Security from Layer 1|Settles on the main chain", "Rollups settle on the main chain, so they borrow much of its {security}.")],
"How Bitcoin Mining Works": [
  ("text:Nonce|The number miners change", "The number miners keep changing is called the {nonce}."),
  ("text:Energy|Real-world cost", "Mining uses a lot of electricity, which is exactly what makes attacks {costly}.")],
"Liquidity and Slippage": [
  ("text:Market order|Fill now, any price", "A {market order} fills immediately at the best available prices, however far it has to go."),
  ("text:Limit order|Only at your price", "A {limit order} only fills at your price or better, but it might not fill at all."),
  ("text:Spread|Gap between buy and sell", "The gap between the best buy and best sell price is called the {spread}. Thin markets have wide spreads.")],
"Fear, Greed and FOMO": [
  ("text:Confirmation bias|Seeing only good news", "Another trap is {confirmation bias}: only reading news that agrees with what you already own."),
  ("text:Loss aversion|Losses hurt twice as much", "And {loss aversion}: losses feel roughly twice as painful as equal gains feel good."),
  ("list:Take breaks;Turn off price alerts;Talk to someone calm", "Taking breaks and turning off constant price alerts can protect your {decisions}."),
  ("line:cycle", "Remember: the market will always be there tomorrow.")],
"Block Explorers": [
  ("text:Address page|Balance and history", "You can also open an {address} page to see its balance and full history."),
  ("bars:1 confirmation=10,3 confirmations=30,6 confirmations=60", "For bitcoin, many services treat {six confirmations}, about an hour, as final."),
  ("list:Check token contracts;Check gas;Check pending transactions", "On Ethereum explorers, you can also verify a token's {contract}, and see current gas prices.")],
"Leverage and Liquidation": [
  ("text:Long vs Short|Betting up or down", "Leverage works both ways: {long} bets on price going up, {short} bets on it going down."),
  ("text:Funding rate|Fee to hold the position", "Many leveraged products also charge a {funding fee} while your position is open."),
  ("list:Isolated margin;Small size;Stop-loss", "Traders who use it limit risk with small sizes and a {stop-loss}.")],
"Tokenomics Basics": [
  ("text:Vesting|Gradual release", "{Vesting} means team and investor tokens are released gradually, often over several years."),
  ("text:Burn|Tokens destroyed", "Some projects {burn} tokens, permanently removing them, to reduce supply."),
  ("compare:Fixed supply;e.g. Bitcoin;21 million max|No fixed cap;e.g. Ether;Supply can change", "Bitcoin has a fixed cap. Ether has {no fixed cap}, but part of its fees are burned."),
  ("list:Token unlock calendars;Project docs;Block explorers", "You can find this in the project's documents, and on token unlock {calendars}.")],
"Crypto Security Checklist": [
  ("text:SIM swap|Phone number hijack", "Why not text messages? Attackers can steal your number in a {SIM swap}."),
  ("text:Token approvals|Permissions you gave apps", "Every time you use a DeFi app, you may give it {permission} to move your tokens."),
  ("list:Separate email;Anti-phishing code", "Use a separate email for crypto accounts, and turn on {anti-phishing codes} if your exchange offers them.")],
"How a Crypto Transaction Works": [
  ("text:Nonce|Each transaction's number", "Each transaction is unique, so it cannot simply be copied and {replayed}."),
  ("text:~10 min|Bitcoin block time", "On Bitcoin, a block arrives about every {10 minutes}. On Ethereum, about every {12 seconds}."),
  ("list:Replace-by-fee;Speed up button", "If a transaction is stuck, some wallets let you {speed it up} by raising the fee.")],
}
