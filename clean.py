import re
import asyncio
import aiohttp
from urllib.parse import urlparse, urlunparse
import pandas as pd

# Full text blob from your first message
TEXT = """
Some must have items in your travel bag which can be super useful on your next trip

Proberos® 5Pcs Mini Carabiners https://amzn.to/3KkS9gd Rs. 259 (Put it on your backpack zips to discourage pickpockets from targeting you) https://amzn.to/3VrZoFF if you have large zipper holes 

Use this with a sturdy lock. The cable is useful but the lock is not that good. Can tie your bags when traveling in trains or keeps bags at hostel lockers etc https://amzn.to/3IE9Vut Rs. 189 or can get this one with built-in lock https://amzn.to/3Ix5DVC Rs. 475 

Luggage Tags https://amzn.to/46WvXB1 Rs. 249 Super useful. I carry them and put them in all backpack and day bag. I take along printed tags of my name + the stay location + address + WA Number + fill in manually the local number. Keep changing the tags as I move places. Helps in case of bag lost and some noble person wants to return it back. Without address/contact details etc he/she cannot help even if they want to.

Portable torch. Always have one with you https://amzn.to/3IClq5A Rs. 283 / Keychain LED Flashlights, Rechargeable Torch

3M 1110 Ear Plugs Corded https://amzn.to/4nf6eKG
Rs. 120 ( A big relief for those snoring passengers in public transport) Want a bit premium ones? Get these https://amzn.to/4mxVyG5 Rs. 299 

Waterproof socks. Yes and if visiting some places where you need them buy it. I have a pair, and it's just peace of mind to walk around. Can combine it with splash proof shoes etc https://amzn.to/42HBwla Rs. 6.4K 

Spigen Waterproof Mobile Pouch https://amzn.to/46iivIn Rs. 764 Pack of 2 https://amzn.to/48vdIEW Rs. 900 

Spigen Leather Passport Card Holder https://amzn.to/3ICpUZY Rs. 1800

Portable bidget https://amzn.to/3Ix6fdS Choose one you like. I cannot afford to carry the electronics ones as I back pack and they're heavy + need space hence I have one such https://amzn.to/4pGCpoc Just buy a water bottle locally. Change cap. You have your own portable bidget

When packing stuff in a suitcase and traveling in rainy season always the risk of the bag getting wet. Use dry bags to pack stuff which in case of any incident you don't want them to get wet https://amzn.to/4nAsnDL

Deera Inflatable Air Column Bag https://amzn.to/47WmjAo Rs. 779 We all love to bring back alcohol, perfumes etc from our trips. Carry along these bags and pack your bottles or other stuff in them. 

Destinio Compression Packing Cubes for Travel, 6 in 1 https://amzn.to/4mwTQ7Y Rs. 1699 or choose from the other tons of options https://amzn.to/4nkTqTk Once you start using cubes for packing you'll never go back to not using them  https://amzn.to/46OWl0x

Foam neck pillows surely work great but pain to carry around and needs space. I used one such https://amzn.to/4gHOSnA Rs. 284. Get one from the international market, which is of sturdy quality if you're comfortable with these. The round thing on the left is a hand pump and fills it up in no time

Indian parents don't like it or maybe don't know about this product. When in crowded places parents be like "Haath match chodna papa/mummy ka" (Dont leave parents hands ok) Visit China and you'll see most of them use it for their kids. BabySafeHouse Anti Lost Wrist Link https://amzn.to/4nGcKdh Rs. 747 Helps much in crowded places. 

Electronic Gadget Organizer Bag https://amzn.to/3KnqLyd Rs. 1650

Also, you can get these safety id bands for your kids https://amzn.to/4nHM7Vg Rs. 400 Write the stay location + your contact details and have them on your kids while on the trip. 

If using air tags for your kids' safety, then you can get one of these multiple holders available https://amzn.to/4pxjM65

Destinio Waist Bag for Man Woman - Anti Theft, Waterproof Zippers and Back Pocket https://amzn.to/46hM7FT Rs. 850 

Destinio World (USA, UK, Canada, Europe, and More) to India Travel Adapter Plug - Type D, 10 Year Warranty https://amzn.to/48vfq9k / Many more here https://amzn.to/3KBMlyY

Pack Collapsible Cup for Travel https://amzn.to/46kVi8s Rs. 340

Must have to avoid mobile being snatched or accidently falling while you're using it. Hand Wrist Strap Lanyard https://amzn.to/4gBYMXN / Alternate https://amzn.to/3KgE4AD Rs. 350 / Other options: https://amzn.to/3K9DVPv

Spigen Rugged Armor Pro Hard Shell Protective Laptop https://amzn.to/4npndKI Rs. 2249. Helps much to carry your laptop in a backpack. 

Will keep adding more stuff. Safe Travels !! 
"""

LINK_REGEX = r"https?://\S+"
CONCURRENCY = 8  # safe concurrent requests

async def resolve_link(session, url, index, sem):
    """Resolves a single URL, keeping track of its original index."""
    async with sem:
        print(f"    -> Resolving (Index {index}): {url}")
        try:
            async with session.head(url, allow_redirects=True, timeout=15) as resp:
                final_url = str(resp.url)
                # Remove query params and fragments for a cleaner final URL
                parsed = urlparse(final_url)
                clean_url = urlunparse((parsed.scheme, parsed.netloc, parsed.path, '', '', ''))
                print(f"       Resolved to: {clean_url}")
                # Return the original index to maintain order
                return index, url, clean_url
        except Exception as e:
            print(f"       [!] Error resolving {url}: {e}")
            # Return the original index, the short URL, and None for the resolved URL
            return index, url, None

async def resolve_links(links):
    sem = asyncio.Semaphore(CONCURRENCY)
    async with aiohttp.ClientSession() as session:
        # Create tasks, passing the index (i) along with the link
        tasks = [resolve_link(session, url, i, sem) for i, url in enumerate(links)]
        # Gather results (which will be returned as a list of tuples: (index, short_url, final_url))
        return await asyncio.gather(*tasks)

def main():
    print("[*] Extracting links from text...")
    # links is a list of strings: ['https://amzn.to/3KkS9gd', 'https://amzn.to/3VrZoFF', ...]
    links = re.findall(LINK_REGEX, TEXT)
    print(f"[+] Found {len(links)} links.")

    # --- ASYNC EXECUTION ---
    try:
        # results will be a list of (index, short_url, final_url) tuples, but out of order
        results_unordered = asyncio.run(resolve_links(links))
    except RuntimeError as e:
        if "cannot run in a different thread" in str(e):
            print("Re-running asyncio in the current context (e.g., Jupyter workaround)...")
            loop = asyncio.get_event_loop()
            results_unordered = loop.run_until_complete(resolve_links(links))
        else:
            raise e

    # --- ORDERING THE RESULTS ---
    # Sort the results based on the original index (the first element in the tuple)
    results_ordered = sorted(results_unordered, key=lambda x: x[0])

    # --- BUILDING THE DATAFRAME ---
    rows = []
    for index, short, resolved in results_ordered:
        # Find snippet around link in original text using the short URL
        link_index = TEXT.find(short)
        if link_index != -1:
            start = max(0, link_index - 80)
            end = min(len(TEXT), link_index + len(short) + 80)
            snippet = TEXT[start:end].replace("", " ").strip()
        else:
            snippet = "Link location not found in original text."
            
        # Use the index to ensure order if needed, though sorting handles this
        rows.append({"description": snippet, "short_url": short, "final_url": resolved})

    df = pd.DataFrame(rows, columns=["description", "short_url", "final_url"])
    print("[*] Final Table (Order preserved):")
    print(df.to_string(index=False))

    # Save to CSV
    try:
        df.to_csv("resolved_travel_links.csv", index=False)
        print("[+] Results successfully saved to resolved_travel_links.csv")
    except Exception as e:
        print(f"[!!!] FAILED to save CSV file: {e}")


if __name__ == "__main__":
    main()