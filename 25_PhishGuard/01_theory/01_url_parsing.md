# 01 · Reading a URL like a browser (RFC 3986)

## Words you need

| Word | Meaning |
|---|---|
| scheme | `http` or `https` - before `://` |
| userinfo | `user:password@` before the host - almost never used by real sites |
| host | the computer the browser really goes to |
| registrable domain | the part someone bought: `evil.ru`, `bbc.co.uk` |
| subdomain | everything before the registrable domain: `paypal.com.` in `paypal.com.evil.ru` |
| percent encoding | `%40` is `@`, `%2F` is `/` |
| Punycode | `xn--...` - how non-English letters are written in a host |

## The parts

```
https://user@www.shop.example.co.uk:8443/a/b/login.php?id=7#top
\___/   \__/ \____________________/ \__/\______________/ \__/ \_/
scheme  user          host          port      path       query fragment
```

## The order of the splits

1. scheme = before `://`
2. fragment = after `#`, query = after `?`
3. authority = before the first `/`, path = the rest
4. decode `%xx` in the authority
5. **host = after the LAST `@`**
6. port = after `:`

## The attacks the parser must get right

| URL | A human reads | The real host | registrable |
|---|---|---|---|
| `http://www.paypal.com@evil.ru/` | paypal.com | evil.ru | evil.ru |
| `http://paypal.com%40evil.ru/` | paypal.com | evil.ru | evil.ru |
| `http://paypal.com.evil.ru/` | paypal.com | paypal.com.evil.ru | evil.ru |
| `http://192.168.0.5/login` | a number | 192.168.0.5 (an IP) | 192.168.0.5 |
| `https://xn--pypal-4ve.com/` | pаypal (Cyrillic а) | xn--pypal-4ve.com | xn--pypal-4ve.com |

`test_same_host_as_urllib_on_real_urls` compares our host with Python's `urllib.parse` on
500 real URLs - the standard library is the judge, but our parser is the one that runs.

## Why split and not one big regex?

A regex like `(a+)+$` on "aaaa...!" can take years (ReDoS - Regular expression Denial of
Service). The URL is **attacker input**, so the parser uses only `split`, and the one regex in
the features is a simple class `[a-z0-9]+`. `test_redos_input_is_fast` checks it.

## Registrable domain - simplified

Take the last two labels (`evil.ru`). When the last two are a known two-part suffix
(`co.uk`, `ac.il`, `com.au` ...) take three (`bbc.co.uk`). Real browsers use the full Public
Suffix List (thousands of entries); our short list is enough for this data - write that in
the book as a limitation.

## Common mistakes

- Taking the host before the `@` instead of after the last one.
- Forgetting `%40`.
- Treating `www.paypal.com.evil.ru` as a PayPal site because it "contains paypal.com".
