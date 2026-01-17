import queue
import requests
import threading
import sys

AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:138.0) Gecko/20100101 Firefox/138.0"
EXTENSIONS = ['.php', '.bak', '.orig', '.inc']
TARGET = "http://testphp.vulnweb.com"
THREADS = 20
WORDLIST = "/home/tejasbansode326/Downloads/all.txt"


def get_words(resume=None):
    words = queue.Queue()

    def extend_words(word):
        if "." in word:
            words.put(f'/{word}')
        else:
            words.put(f'/{word}/')

        for ext in EXTENSIONS:
            words.put(f'/{word}{ext}')

    with open(WORDLIST, "r") as f:
        raw_words = f.read().split()

    found_resume = False
    for word in raw_words:
        if resume:
            if word == resume:
                found_resume = True
                print(f"Resuming from: {resume}")
            elif not found_resume:
                continue

        extend_words(word)

    return words


def dir_bruter(words):
    headers = {'User-Agent': AGENT}

    while not words.empty():
        path = words.get()
        url = f"{TARGET}{path}"

        try:
            r = requests.get(url, headers=headers, timeout=5)
        except requests.exceptions.RequestException:
            sys.stderr.write('x')
            sys.stderr.flush()
            continue

        if r.status_code == 200:
            print(f"\n[+] Found: {url}")
        elif r.status_code == 404:
            sys.stderr.write('.')
            sys.stderr.flush()
        else:
            print(f"\n[{r.status_code}] {url}")


if __name__ == '__main__':
    words = get_words()
    print("Starting scan...")
    
    for _ in range(THREADS):
        t = threading.Thread(target=dir_bruter, args=(words,))
        t.daemon = True
        t.start()

    words.join()
