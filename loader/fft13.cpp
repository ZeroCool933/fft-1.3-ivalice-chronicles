// version.dll next to FFT_classic.exe: puts the data of fft13.dat (FFT 1.3) in the game's memory. No game file is changed.
// FFT_classic.exe takes fft13.dat, FFT_enhanced.exe takes fft13e.dat. Uninstall: delete version.dll and those two. In any other program it does nothing.
#include <windows.h>
#include <cstdio>
#include <cstdint>
#include <cstring>
#include <map>
#include <string>
#include <vector>
#include <intrin.h>
#include "MinHook.h"
#ifndef FT13_TEST
#define REALDLL "\\\\.\\GLOBALROOT\\SystemRoot\\System32\\version."
#pragma comment(lib, "user32")
#pragma comment(linker, "/export:GetFileVersionInfoA=" REALDLL "GetFileVersionInfoA,@1")
#pragma comment(linker, "/export:GetFileVersionInfoByHandle=" REALDLL "GetFileVersionInfoByHandle,@2")
#pragma comment(linker, "/export:GetFileVersionInfoExA=" REALDLL "GetFileVersionInfoExA,@3")
#pragma comment(linker, "/export:GetFileVersionInfoExW=" REALDLL "GetFileVersionInfoExW,@4")
#pragma comment(linker, "/export:GetFileVersionInfoSizeA=" REALDLL "GetFileVersionInfoSizeA,@5")
#pragma comment(linker, "/export:GetFileVersionInfoSizeExA=" REALDLL "GetFileVersionInfoSizeExA,@6")
#pragma comment(linker, "/export:GetFileVersionInfoSizeExW=" REALDLL "GetFileVersionInfoSizeExW,@7")
#pragma comment(linker, "/export:GetFileVersionInfoSizeW=" REALDLL "GetFileVersionInfoSizeW,@8")
#pragma comment(linker, "/export:GetFileVersionInfoW=" REALDLL "GetFileVersionInfoW,@9")
#pragma comment(linker, "/export:VerFindFileA=" REALDLL "VerFindFileA,@10")
#pragma comment(linker, "/export:VerFindFileW=" REALDLL "VerFindFileW,@11")
#pragma comment(linker, "/export:VerInstallFileA=" REALDLL "VerInstallFileA,@12")
#pragma comment(linker, "/export:VerInstallFileW=" REALDLL "VerInstallFileW,@13")
#pragma comment(linker, "/export:VerLanguageNameA=" REALDLL "VerLanguageNameA,@14")
#pragma comment(linker, "/export:VerLanguageNameW=" REALDLL "VerLanguageNameW,@15")
#pragma comment(linker, "/export:VerQueryValueA=" REALDLL "VerQueryValueA,@16")
#pragma comment(linker, "/export:VerQueryValueW=" REALDLL "VerQueryValueW,@17")
#endif
static std::wstring g_dir; static std::vector<uint8_t> g_dat; static uint8_t* g_base;
struct File { const uint8_t* p; uint32_t n; }; static std::map<uint32_t, File> g_files;
static SRWLOCK g_logLock = SRWLOCK_INIT;      // the game loads tables from several threads at once
struct LogLock { LogLock() { AcquireSRWLockExclusive(&g_logLock); } ~LogLock() { ReleaseSRWLockExclusive(&g_logLock); } };
static void Log(const char* f, ...) {
    LogLock lock;
    FILE* h = _wfopen((g_dir + L"fft13.log").c_str(), L"a"); if (!h) return;
    va_list a; va_start(a, f); vfprintf(h, f, a); va_end(a); fputc('\n', h); fclose(h);
}
// the game's own reader: file number, first 2048-byte sector, size, where to
static const uint32_t kRead = 0x15e13c; static const uint8_t kReadHead[] = {0x48,0x89,0x5c,0x24,0x08,0x48,0x89,0x6c,0x24,0x10,0x48,0x89,0x74,0x24,0x18,0x57,0x48,0x83,0xec,0x30};
typedef int64_t (*Read_t)(int, int, uint32_t, void*); static Read_t g_read;
static int64_t MyRead(int file, int sector, uint32_t size, void* to) {
    auto f = g_files.find((uint32_t)file); if (f == g_files.end()) return g_read(file, sector, size, to);
    // files the game does not know (5000 and up) are answered here alone; the game's reader clears this mark after every read
    int64_t r = 0; if (file >= 5000) *(uint32_t*)(g_base + 0xa329c4) = 0; else r = g_read(file, sector, size, to);
    uint64_t at = (uint64_t)(uint32_t)sector * 2048;
    if (to && at < f->second.n) { uint64_t n = f->second.n - at; if (n > size) n = size; memcpy(to, f->second.p + at, (size_t)n);
        if (file >= 5000 && n < size) memset((uint8_t*)to + n, 0, size - (size_t)n); }
    static int seen = 0; if (seen < 400) { seen++; Log("file %d sector %d size %u from 1.3", file, sector, size); }
    return r;
}
// the game's own text opener: text number (0..45) -> size, -1 already open, 0 not found. It leaves the text in a table of pointers and one of sizes.
// The texts of fft13.dat are 0x10000 + number: size and crc32 of the game's own text, then the new one. Another language does not match and stays.
static const uint32_t kText = 0x12474c, kClose = 0x124850, kAlloc = 0x10420, kTextAt = 0x2942a70, kTextSize = 0x2942be0;
static const uint8_t kTextHead[] = {0x48,0x89,0x5c,0x24,0x08,0x48,0x89,0x6c,0x24,0x10,0x48,0x89,0x74,0x24,0x18,0x57,0x41,0x56,0x41,0x57};
static const uint8_t kCloseHead[] = {0x48,0x89,0x5c,0x24,0x08,0x57,0x48,0x83,0xec,0x20,0x48,0x63,0xd9}, kAllocHead[] = {0x48,0x83,0xec,0x28,0x48,0x8b,0x15};
typedef int (*Text_t)(int); static Text_t g_text; static void (*g_close)(int); static void* (*g_alloc)(size_t);
static std::map<uint32_t, File> g_texts;
static uint32_t Crc(const uint8_t* p, size_t n) { uint32_t c = ~0u; while (n--) { c ^= *p++; for (int i = 0; i < 8; i++) c = c >> 1 ^ (c & 1 ? 0xedb88320u : 0); } return ~c; }
static int MyText(int id) {
    int n = g_text(id); auto f = g_texts.find((uint32_t)id); if (n <= 0 || f == g_texts.end()) return n;
    auto at = (uint8_t**)(g_base + kTextAt) + id; auto size = (uint64_t*)(g_base + kTextSize) + id; uint32_t on, oc; memcpy(&on, f->second.p, 4); memcpy(&oc, f->second.p + 4, 4);
    static int seen = 0; bool say = seen < 200; if (say) seen++;
    if (!*at || (uint32_t)n != on || Crc(*at, on) != oc) { if (say) Log("text %d is not the English one: left as it is", id); return n; }
    uint32_t m = f->second.n - 8; auto b = (uint8_t*)g_alloc(m); if (!b) return n;
    memcpy(b, f->second.p + 8, m); g_close(id); *at = b; *size = m; if (say) Log("text %d from 1.3 (%u -> %u)", id, on, m); return (int)m;
}
// ---- FFT_enhanced.exe. Its reader of files (file number, sector, size, where) and the step that takes a table just read from disk (nxd).
// The tables of fft13e.dat are 0x10000 + n: size and crc32 of the game's own table, then the new one. The new one goes in memory of the game's own
// allocator in place of the old one, so the game frees it as always. Another language does not match and stays.
static bool g_enh; static const uint32_t kERead = 0x2f40c4, kEBind = 0x3d3f3c, kEAlloc = 0x11750, kEFree = 0x11804;
static const uint8_t kEReadHead[] = {0x48,0x89,0x5c,0x24,0x08,0x48,0x89,0x6c,0x24,0x10,0x48,0x89,0x74,0x24,0x18,0x57,0x48,0x83,0xec,0x30,0x80,0x3d};
static const uint8_t kEBindHead[] = {0x48,0x89,0x5c,0x24,0x08,0x48,0x89,0x74,0x24,0x10,0x48,0x89,0x7c,0x24,0x18,0x41,0x56,0x48,0x83,0xec,0x20,0x4c,0x8b,0x72,0x38};
typedef int64_t (*ERead_t)(int, int, uint32_t, void*); static ERead_t g_eread;
typedef int64_t (*Bind_t)(uint8_t*, uint8_t*); static Bind_t g_bind; static void* (*g_ealloc)(size_t, void*, size_t); static void (*g_efree)(void*, void*, size_t);
static int64_t MyERead(int file, int sector, uint32_t size, void* to) {
    int64_t r = g_eread(file, sector, size, to); auto f = g_files.find((uint32_t)file); if (f == g_files.end() || !to) return r;
    uint64_t at = (uint64_t)(uint32_t)sector * 2048; if (at < f->second.n) { uint64_t n = f->second.n - at; if (n > size) n = size; memcpy(to, f->second.p + at, (size_t)n); }
    static int seen = 0; if (seen < 200) { seen++; Log("file %d sector %d size %u from 1.3", file, sector, size); }
    return r;
}
static int64_t MyBind(uint8_t* table, uint8_t* h) {
    uint8_t* d = *(uint8_t**)(h + 0x38); uint64_t n = *(uint64_t*)(h + 0x40);
    if (d && n >= 0x30 && !memcmp(d, "NXDF", 4)) { uint32_t crc = 0; bool have = false;
        for (auto& f : g_texts) { uint32_t on, oc; memcpy(&on, f.second.p, 4); memcpy(&oc, f.second.p + 4, 4); if (on != n) continue;
            if (!have) { crc = Crc(d, (size_t)n); have = true; } if (crc != oc) continue;
            uint32_t m = f.second.n - 8; auto b = (uint8_t*)g_ealloc(m, *(void**)table, 16); if (!b) { Log("table %u: no memory, left as it is", f.first); break; }
            memcpy(b, f.second.p + 8, m); *(uint8_t**)(h + 0x38) = b; *(uint64_t*)(h + 0x40) = m; g_efree(d, nullptr, 0); Log("table %u from 1.3 (%u -> %u)", f.first, on, m); break; } }
    return g_bind(table, h);
}
// Battle drawings of fft13e.dat, 0x20000 + n: piece n of the remake's g2d.dat, ready to use. The game knows 2450; the ones after that are ours alone, so its
// own reading of them is skipped (it would look past its table). 0x30000: portrait numbers, pairs (asked, given). Their pictures are in 0012.pac, a pack of
// our own beside the game's twelve; without it the portraits stay as they were.
static const uint32_t kSheetLoad = 0x3d2450, kSheetRead = 0x3d25d8, kG2d = 0xd3ad58, kPieces = 2450, kFace = 0xf8338, kPacks = 0x92928, kPackOne = 0x92a04;
static const uint8_t kSheetLoadHead[] = {0x48,0x89,0x5c,0x24,0x08,0x48,0x89,0x6c,0x24,0x10,0x48,0x89,0x74,0x24,0x18,0x57,0x41,0x56,0x41,0x57}, kSheetReadHead[] = {0x40,0x53,0x56,0x57,0x48,0x81,0xec,0x90,0x00,0x00,0x00,0x48,0x8b,0x05,0x46,0x9a,0x3a,0x00,0x48,0x33}, kFaceHead[] = {0x8b,0xd1,0x83,0xf9,0x38,0x0f,0x8f,0xb1,0x00,0x00,0x00,0x0f,0x84,0xd9,0x00,0x00,0x00,0x83,0xf9,0x2a}, kPacksHead[] = {0x48,0x89,0x5c,0x24,0x08,0x48,0x89,0x74,0x24,0x10,0x48,0x89,0x7c,0x24,0x18,0x55,0x48,0x8b,0xec,0x48}, kPackOneHead[] = {0x48,0x89,0x5c,0x24,0x18,0x55,0x56,0x57,0x48,0x81,0xec,0x80,0x00,0x00,0x00,0x48,0x8b,0x05,0x16,0x96};
static decltype(g_files) g_sheets; static std::map<uint32_t, uint32_t> g_faces; static bool g_pack;
typedef uint64_t (*SheetLoad_t)(void*, uint32_t, uint64_t, uint32_t); static SheetLoad_t g_sheetLoad;
typedef uint64_t (*SheetRead_t)(void*, uint32_t, uint8_t*); static SheetRead_t g_sheetRead;
typedef uint64_t (*Face_t)(uint32_t); static Face_t g_face; typedef uint64_t (*Packs_t)(void*); static Packs_t g_packs;
static uint64_t MySheetLoad(void* pack, uint32_t first, uint64_t last, uint32_t keep) {
    if (first >= kPieces && pack == *(void**)(g_base + kG2d) && g_sheets.count(first)) return 0; return g_sheetLoad(pack, first, last, keep);
}
static uint64_t MySheetRead(void* pack, uint32_t n, uint8_t* to) {
    if (pack == *(void**)(g_base + kG2d)) { auto f = g_sheets.find(n); if (f != g_sheets.end() && to) { memcpy(to, f->second.p, f->second.n); static int seen = 0; if (seen < 60) { seen++; Log("drawing %u from 1.3", n); } return f->second.n; } }
    return g_sheetRead(pack, n, to);
}
static uint64_t MyFace(uint32_t n) { if (g_pack) { auto f = g_faces.find(n); if (f != g_faces.end()) return f->second; } return g_face(n); }
static uint64_t MyPacks(void* m) {
    uint64_t r = g_packs(m); if ((int32_t)r < 0) return r;
    if (GetFileAttributesW((g_dir + L"data\\enhanced\\0012.pac").c_str()) == INVALID_FILE_ATTRIBUTES) { Log("0012.pac is missing: portraits left as they are"); return r; }
    int32_t q = (int32_t)((uint64_t (*)(void*, const char*))(g_base + kPackOne))(m, "0012.pac"); g_pack = q >= 0; Log("0012.pac: %s (%x)", g_pack ? "in" : "refused", (unsigned)q); return r;
}
// ---- What this port adds to Enhanced on top of 1.3 (data: re/ivalice_extra.py)
struct Fn { uint32_t at; uint8_t head[20]; };
static const Fn kJobList = {0x28662c, {0x48,0x83,0xec,0x28,0x0f,0xb6,0xc1,0x45,0x8b,0xc8,0x4c,0x8b,0xd2,0xc6,0x05,0x66,0xd6,0xd6,0x02,0x01}};
static const Fn kJobState = {0x368b4c, {0x48,0x8b,0xc4,0x48,0x89,0x58,0x08,0x48,0x89,0x70,0x10,0x48,0x89,0x78,0x18,0x55,0x41,0x56,0x41,0x57}};
static const Fn kJobFill = {0x368424, {0x48,0x8b,0xc4,0x48,0x89,0x58,0x08,0x48,0x89,0x70,0x10,0x48,0x89,0x78,0x18,0x55,0x41,0x54,0x41,0x55}};
static const Fn kMask = {0x348684, {0x48,0x8b,0xc4,0x48,0x89,0x58,0x08,0x48,0x89,0x68,0x10,0x48,0x89,0x70,0x18,0x57,0x41,0x54,0x41,0x55}};
static const Fn kSets = {0x2866e4, {0x48,0x89,0x5c,0x24,0x18,0x57,0x48,0x83,0xec,0x60,0x48,0x8b,0x05,0x3b,0x59,0x4f,0x00,0x48,0x33,0xc4}};
static const Fn kSetPairs = {0x28a7c0, {0x48,0x89,0x5c,0x24,0x18,0x57,0x48,0x83,0xec,0x60,0x48,0x8b,0x05,0x5f,0x18,0x4f,0x00,0x48,0x33,0xc4}};
static const Fn kFrInit = {0xccec0, {0x48,0x89,0x5c,0x24,0x18,0x55,0x56,0x57,0x41,0x54,0x41,0x55,0x41,0x56,0x41,0x57,0x48,0x8d,0x6c,0x24}};
static const Fn kFrDraw = {0xcd458, {0x48,0x89,0x5c,0x24,0x10,0x55,0x56,0x57,0x41,0x54,0x41,0x55,0x41,0x56,0x41,0x57,0x48,0x8d,0xac,0x24}};
static const Fn kFrParse = {0x26e484, {0x48,0x8b,0xc4,0x48,0x89,0x58,0x08,0x48,0x89,0x68,0x10,0x48,0x89,0x70,0x18,0x48,0x89,0x78,0x20,0x41}};
static const Fn kWorldKeys = {0x2d0ee0, {0x48,0x89,0x5c,0x24,0x08,0x48,0x89,0x6c,0x24,0x18,0x56,0x57,0x41,0x54,0x41,0x55,0x41,0x57,0x48,0x83}};
static const Fn kDeploy = {0x1ee518, {0x48,0x89,0x5c,0x24,0x08,0x57,0x48,0x83,0xec,0x30,0x66,0x0f,0x6f,0x05,0xd6,0x55,0x53,0x00,0x48,0x8d}};
static const Fn kBuild = {0x275ca4, {0x48,0x89,0x5c,0x24,0x18,0x55,0x56,0x57,0x48,0x83,0xec,0x50,0x48,0x8b,0x05,0x79,0x63,0x50,0x00,0x48}};
static const Fn kStore = {0x274eb8, {0x48,0x89,0x5c,0x24,0x10,0x48,0x89,0x6c,0x24,0x18,0x56,0x57,0x41,0x54,0x41,0x56,0x41,0x57,0x48,0x83}};
static const Fn kStamp = {0x279508, {0x32,0xd2,0x4c,0x8d,0x0d,0x21,0xe9,0xf2,0x00,0x41,0xbb,0x36,0x00,0x00,0x00,0x88,0x91,0x23,0x01,0x00}};
static const Fn* const kExtra[] = {&kJobList, &kJobState, &kJobFill, &kMask, &kSets, &kSetPairs, &kFrInit, &kFrDraw, &kFrParse, &kWorldKeys, &kDeploy, &kBuild, &kStore, &kStamp};
template <class T> static T& At(uint32_t rva) { return *(T*)(g_base + rva); }
static uint8_t* Party(int i) { return At<uint8_t*>(0x1800f50 + 8 * i); }       // the record the menus use: +0x24 job, +0x70 flags, +0x72 whose look
// 1. The two jobs hidden in the game's code (160 and 161) get a page of their own in Change Job: the grid holds 19 and the list has them in places 19 and 20.
typedef int64_t (*Any_t)(void*, void*, void*, void*); static Any_t g_jobState, g_sets, g_setPairs, g_frInit, g_frDraw, g_worldKeys, g_deploy;
typedef int64_t (*JobList_t)(uint8_t, int16_t*, int); static JobList_t g_jobList; static void (*g_jobFill)(); static bool g_page;
// Gaffgarion has one drawing (0x17) and two jobs: the guest of chapter 1 and the enemy who joins later (0x11), who must be able to go back to his own
static bool Turned(int who) { uint8_t* u = Party(who); auto v = At<uint32_t*>(0x78dce8); return u && u[0x72] == 0x17 && v && v[0x83] & 2; }
static int64_t MyJobList(uint8_t who, int16_t* list, int mode) {
    int64_t n = g_jobList(who, list, mode); if (n > 0 && (list[0] & 0x3ff) == 0x17 && Turned(who)) list[0] = (int16_t)(list[0] & ~0x3ff | 0x11);
    if (list != &At<int16_t>(0x3c51890) || !g_page || n < 3) return n;
    int k = 1; for (int i = 3; i < n; i++) { int j = list[i] & 0x3ff; if ((j == 160 || j == 161) && k < 3) { int16_t t = list[k]; list[k++] = list[i]; list[i] = t; } } return n;      // they change places with the second and the third: every cell stays a real job
}
static bool PageKey() {
    static DWORD (WINAPI* pad)(DWORD, void*); static bool asked; if (!asked) { asked = true; HMODULE m = LoadLibraryW(L"xinput1_4.dll"); if (m) pad = (DWORD (WINAPI*)(DWORD, void*))GetProcAddress(m, "XInputGetState"); }
    DWORD pid = 0; GetWindowThreadProcessId(GetForegroundWindow(), &pid); if (pid != GetCurrentProcessId()) return false; if (GetAsyncKeyState(VK_TAB) & 0x8000) return true;
    static DWORD wait; if (!pad || GetTickCount() < wait) return false; struct { DWORD n; WORD b; uint8_t r[10]; } s = {}; if (pad(0, &s)) { wait = GetTickCount() + 2000; return false; } return s.b & 0x80;    // the right stick, pressed
}
static int64_t MyJobState(void* a, void* b, void* c, void* d) {
    static bool down; uint8_t* s = At<uint8_t*>(0x3cd9dc0); int now = s ? *(int*)(s + 0x348c) : 0;
    if (s && (now == 1400 || now == 1401) && now == *(int*)(s + 0x3488)) { bool k = PageKey(); if (k && !down) { g_page = !g_page; At<int16_t>(0x3c51880) = 0; g_jobFill(); } down = k; }
    return g_jobState(a, b, c, d);
}
// They open with their levels (the game counts requirements for the first 19 jobs only). Not for the units a battle makes: one of them could take a job by its number.
typedef uint32_t (*Mask_t)(const uint8_t*, uint8_t, void*, int); static Mask_t g_mask;
static uint32_t MyMask(const uint8_t* lv, uint8_t flags, void* c, int kills) {
    uint32_t r = g_mask(lv, flags, c, kills); if (flags & 0x20 || (uint8_t*)_ReturnAddress() - g_base == 0x276ae5) return r; r &= ~12u;
    if (lv[6] >= 0x88 && (lv[6] & 15) >= 8 && lv[7] >= 0x88 && (lv[7] & 15) >= 8) r |= 8; if (lv[0] >= 0x66 && (lv[0] & 15) >= 6) r |= 4; return r;
}
// 2. A boss keeps his other command among the ones he can choose: no job gives it.
static std::map<uint8_t, uint8_t> g_second;
static uint8_t Second(void* who) { uint8_t* u = Party((int16_t)(intptr_t)who); if (!u || u[0x72] == 0x17 && !Turned((int16_t)(intptr_t)who)) return 0; auto f = g_second.find(u[0x72]); return f == g_second.end() ? 0 : f->second; }
static int64_t MySets(void* who, void* out, void* c, void* d) {
    int64_t n = g_sets(who, out, c, d); uint8_t s = Second(who); auto o = (int16_t*)out; if (s && n >= 0 && n < 22) { o[n] = s; o[n + 1] = -1; n++; } return n;
}
static int64_t MySetPairs(void* who, void* out, void* c, void* d) {
    int64_t n = g_setPairs(who, out, c, d); uint8_t s = Second(who); auto o = (int16_t*)out; if (s && n >= 0 && n < 22) { memcpy(o + 4 * n + 4, o + 4 * n, 8); o[4 * n] = *(int16_t*)(Party((int16_t)(intptr_t)who) + 0x24); o[4 * n + 1] = s; n++; } return n;
}
// 3. The menus read the pieces of the two seraphs (looks 0x41 and 0x49) from an empty file, so they came out in bits: their own two tables, with memory of their own.
static uint8_t g_pieces[2][0xd08], g_pool[2][0x3000]; static bool g_havePieces;
static int64_t MyFrInit(void* a, void* b, void* c, void* d) {
    int64_t r = g_frInit(a, b, c, d); if (g_havePieces) return r; static uint8_t file[4096]; auto keep = At<uint8_t*>(0xce3258);
    for (int k = 0; k < 2; k++) { ((ERead_t)(g_base + kERead))(51 + k, 0, k ? 4096 : 2048, file); At<uint8_t*>(0xce3258) = g_pool[k]; ((void (*)(void*, void*))(g_base + kFrParse.at))(g_pieces[k], file); }
    At<uint8_t*>(0xce3258) = keep; g_havePieces = true; Log("pieces of the two seraphs: ready"); return r;
}
static int64_t MyFrDraw(void* a, void* b, void* slot, void* d) {
    if (g_havePieces) { uint16_t look = *(uint16_t*)((uint8_t*)a + 0x2c * (int64_t)(int)(intptr_t)slot + 0xb840); if (look == 0x41 || look == 0x49) memcpy((uint8_t*)a + 0x4128, g_pieces[look == 0x49], 0xd08); }
    return g_frDraw(a, b, slot, d);
}
// 4. The bosses beaten join, as in the PS1 version: when the story has passed them, once each (variable 0x83 of the story, that no script uses, goes in the save).
#pragma pack(push, 1)
struct Join { int16_t progress; uint16_t first, last; uint8_t known[2], second, demon, z[2], unit[40]; };
#pragma pack(pop)
static std::vector<Join> g_joins;
static uint8_t* Saved(int i) { return g_base + 0x11a7d10 + 600 * i; }
static void SomeMonster();
static void Joins() {
    SomeMonster();
    auto v = At<uint32_t*>(0x78dce8); if (!v || !v[0x6e] && !v[0x27]) return; int level = 1, room = -1, story = (int)v[0x6e], event = (int)v[0x27];
    for (int i = 0; i < 50; i++) { uint8_t* s = Saved(i); if (s[1] == 0xff) { if (room < 0) room = i; } }
    for (int i = 0; i < 50; i++) { uint8_t* s = Saved(i); if (s[1] != 0xff && s[0x1d] <= 99 && s[0x1d] > level) level = s[0x1d]; }
    for (size_t i = 0; i < g_joins.size(); i++) {
        if (room < 0) return; Join j = g_joins[i]; if (v[0x83] >> i & 1 || story < j.progress && (event < j.first || event > j.last)) continue;
        alignas(16) uint8_t w[512] = {}; static uint8_t unit[40]; memcpy(unit, j.unit, 40); unit[3] = (uint8_t)level;
        auto spawn = At<uint8_t*>(0x11a3868); At<uint8_t*>(0x11a3868) = unit; w[1] = 0x20; w[2] = 0xff; w[0x1b5] = 1; w[0x1bc] = 0xff;      // as the game does to make the first party from a list
        int bad = ((int (*)(void*, void*, int, int, void*))(g_base + kBuild.at))(w, unit, 1, 0, nullptr); At<uint8_t*>(0x11a3868) = spawn; if (bad) { Log("%u could not join", unit[0]); v[0x83] |= 1u << i; continue; }
        w[0xa2] |= j.known[0]; w[0xa3] |= j.known[1]; w[0x13] = j.second; if (j.second == 6) w[0xa5] = w[0xa6] = 0xff;      // items: he knows them all, as in his battle
        if (j.demon) { uint32_t h = w[0x7b] | w[0x7c] << 8 | w[0x7d] << 16; h = h > 0x555555 ? 0xffffff : h * 3; w[0x7b] = (uint8_t)h; w[0x7c] = (uint8_t)(h >> 8); w[0x7d] = (uint8_t)(h >> 16); }
        ((int (*)(void*, int))(g_base + kStore.at))(w, 0); uint8_t* s = Saved(room); if (s[1] == 0xff) { Log("%u could not be stored", unit[0]); return; }
        ((void (*)(void*))(g_base + kStamp.at))(s); v[0x83] |= 1u << i; Log("boss %u joins (place %d, level %d, story %d, event %x)", unit[0], room, level, story, event);
        for (room = 0; room < 50 && Saved(room)[1] != 0xff; room++) {} if (room == 50) room = -1;
    }
}
static int64_t MyWorldKeys(void* a, void* b, void* c, void* d) { static int n; if (n++ % 30 == 0) Joins(); return g_worldKeys(a, b, c, d); }
static int64_t MyDeploy(void* a, void* b, void* c, void* d) { Joins(); return g_deploy(a, b, c, d); }
// The game's compiler knows which registers each function leaves alone, and two callers of the list of jobs count on r10 and r11: this step saves them all
// (from my trainer; the callers of a function that need it: FFTTrainer/tools/clobber.py)
static const uint8_t kKeep[] = {
    0x48,0x81,0xec,0x08,0x01,0x00,0x00,0x48,0x89,0x4c,0x24,0x60,0x48,0x89,0x54,0x24,0x68,0x4c,0x89,0x44,0x24,0x70,0x4c,0x89,0x4c,0x24,0x78,0x4c,0x89,0x94,0x24,0x80,
    0x00,0x00,0x00,0x4c,0x89,0x9c,0x24,0x88,0x00,0x00,0x00,0x0f,0x11,0x84,0x24,0x90,0x00,0x00,0x00,0x0f,0x11,0x8c,0x24,0xa0,0x00,0x00,0x00,0x0f,0x11,0x94,0x24,0xb0,
    0x00,0x00,0x00,0x0f,0x11,0x9c,0x24,0xc0,0x00,0x00,0x00,0x0f,0x11,0xa4,0x24,0xd0,0x00,0x00,0x00,0x0f,0x11,0xac,0x24,0xe0,0x00,0x00,0x00,0x48,0x8b,0x84,0x24,0x30,
    0x01,0x00,0x00,0x48,0x89,0x44,0x24,0x20,0x48,0x8b,0x84,0x24,0x38,0x01,0x00,0x00,0x48,0x89,0x44,0x24,0x28,0x48,0x8b,0x84,0x24,0x40,0x01,0x00,0x00,0x48,0x89,0x44,
    0x24,0x30,0x48,0x8b,0x84,0x24,0x48,0x01,0x00,0x00,0x48,0x89,0x44,0x24,0x38,0x48,0x8b,0x84,0x24,0x50,0x01,0x00,0x00,0x48,0x89,0x44,0x24,0x40,0x48,0x8b,0x84,0x24,
    0x58,0x01,0x00,0x00,0x48,0x89,0x44,0x24,0x48,0x48,0x8b,0x84,0x24,0x60,0x01,0x00,0x00,0x48,0x89,0x44,0x24,0x50,0x48,0x8b,0x84,0x24,0x68,0x01,0x00,0x00,0x48,0x89,
    0x44,0x24,0x58,0x48,0xb8,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0xff,0xd0,0x48,0x8b,0x4c,0x24,0x60,0x48,0x8b,0x54,0x24,0x68,0x4c,0x8b,0x44,0x24,0x70,0x4c,0x8b,
    0x4c,0x24,0x78,0x4c,0x8b,0x94,0x24,0x80,0x00,0x00,0x00,0x4c,0x8b,0x9c,0x24,0x88,0x00,0x00,0x00,0x0f,0x10,0x84,0x24,0x90,0x00,0x00,0x00,0x0f,0x10,0x8c,0x24,0xa0,
    0x00,0x00,0x00,0x0f,0x10,0x94,0x24,0xb0,0x00,0x00,0x00,0x0f,0x10,0x9c,0x24,0xc0,0x00,0x00,0x00,0x0f,0x10,0xa4,0x24,0xd0,0x00,0x00,0x00,0x0f,0x10,0xac,0x24,0xe0,
    0x00,0x00,0x00,0x48,0x81,0xc4,0x08,0x01,0x00,0x00,0xc3,
};
static const size_t kKeepTarget = 197, kKeepSize = (sizeof kKeep + 15) & ~15ull;
static void* Keep(void* mine) {
    auto p = (uint8_t*)VirtualAlloc(nullptr, kKeepSize, MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE); if (!p) return nullptr;
    memcpy(p, kKeep, sizeof kKeep); memcpy(p + kKeepTarget, &mine, 8); DWORD was; VirtualProtect(p, kKeepSize, PAGE_EXECUTE_READ, &was); return p;
}
// The game paints the small faces of the whole party before each battle; a boss placed before the first monster made it read the colours of "the last
// monster seen", and there was none: it fell. From now on there is always one (job 0x5e).
static void SomeMonster() { auto& p = At<uint8_t*>(0x37a01a0); if (!p) p = g_base + 0x785e30 + 49 * 0x5e; }
static bool ExtraFits() { for (auto f : kExtra) if (memcmp(g_base + f->at, f->head, 20)) return false; return true; }
static bool ExtraHooks() {
    g_jobFill = (void (*)())(g_base + kJobFill.at); SomeMonster(); void* keep = Keep((void*)MyJobList); if (!keep) return false; auto H = [](const Fn& f, void* mine, void* theirs) { return MH_CreateHook(g_base + f.at, mine, (void**)theirs) == MH_OK; };
    return H(kJobList, keep, &g_jobList) && H(kJobState, (void*)MyJobState, &g_jobState) && H(kMask, (void*)MyMask, &g_mask) && H(kSets, (void*)MySets, &g_sets) && H(kSetPairs, (void*)MySetPairs, &g_setPairs)
        && H(kFrInit, (void*)MyFrInit, &g_frInit) && H(kFrDraw, (void*)MyFrDraw, &g_frDraw) && H(kWorldKeys, (void*)MyWorldKeys, &g_worldKeys) && H(kDeploy, (void*)MyDeploy, &g_deploy);
}
static bool Load() {
    FILE* h = _wfopen((g_dir + (g_enh ? L"fft13e.dat" : L"fft13.dat")).c_str(), L"rb"); if (!h) return false;
    fseek(h, 0, SEEK_END); long n = ftell(h); fseek(h, 0, SEEK_SET); if (n > 0) { g_dat.resize(n); if (fread(g_dat.data(), 1, n, h) != (size_t)n) g_dat.clear(); } fclose(h);
    return g_dat.size() > 16 && !memcmp(g_dat.data(), "FT13", 4);
}
static void Start(HMODULE game) {
    g_base = (uint8_t*)game; auto nt = (IMAGE_NT_HEADERS*)(g_base + ((IMAGE_DOS_HEADER*)g_base)->e_lfanew);
    if (g_dir.empty()) { wchar_t exe[MAX_PATH]; GetModuleFileNameW(game, exe, MAX_PATH); g_dir = exe; size_t s = g_dir.find_last_of(L'\\');
        g_enh = !_wcsicmp(g_dir.c_str() + s + 1, L"FFT_enhanced.exe"); if (!g_enh && _wcsicmp(g_dir.c_str() + s + 1, L"FFT_classic.exe")) return; g_dir.resize(s + 1); }
    DeleteFileW((g_dir + L"fft13.log").c_str());
    if (!Load()) { Log("%s is missing or damaged: nothing changed", g_enh ? "fft13e.dat" : "fft13.dat"); return; }
    const uint8_t* p = g_dat.data(); const uint8_t* end = p + g_dat.size(); uint32_t ts, edits, files; memcpy(&ts, p + 4, 4); memcpy(&edits, p + 8, 4); memcpy(&files, p + 12, 4);
    bool other = ts != nt->FileHeader.TimeDateStamp;
    if (g_enh) other = other || memcmp(g_base + kERead, kEReadHead, sizeof kEReadHead) || memcmp(g_base + kEBind, kEBindHead, sizeof kEBindHead)
        || memcmp(g_base + kSheetLoad, kSheetLoadHead, sizeof kSheetLoadHead) || memcmp(g_base + kSheetRead, kSheetReadHead, sizeof kSheetReadHead)
        || memcmp(g_base + kFace, kFaceHead, sizeof kFaceHead) || memcmp(g_base + kPacks, kPacksHead, sizeof kPacksHead) || memcmp(g_base + kPackOne, kPackOneHead, sizeof kPackOneHead) || !ExtraFits();
    else other = other || memcmp(g_base + kRead, kReadHead, sizeof kReadHead) || memcmp(g_base + kText, kTextHead, sizeof kTextHead)
        || memcmp(g_base + kClose, kCloseHead, sizeof kCloseHead) || memcmp(g_base + kAlloc, kAllocHead, sizeof kAllocHead);
    if (other) { Log("this is another version of the game: nothing changed"); return; }
    struct Ed { uint32_t at; uint16_t n; const uint8_t* a; }; std::vector<Ed> E; const uint8_t* q = p + 16; uint32_t bad = 0;
    for (uint32_t i = 0; i < edits; i++) { Ed e; if (q + 6 > end) { bad++; break; } memcpy(&e.at, q, 4); memcpy(&e.n, q + 4, 2); e.a = q + 6; q += 6 + 2 * e.n;
        if (q > end || e.at + e.n > nt->OptionalHeader.SizeOfImage || memcmp(g_base + e.at, e.a, e.n)) { bad++; if (q > end) break; } E.push_back(e); }
    for (uint32_t i = 0; i < files && !bad; i++) { uint32_t k, n; if (q + 8 > end) { bad++; break; } memcpy(&k, q, 4); memcpy(&n, q + 4, 4); q += 8; if (n > (size_t)(end - q)) { bad++; break; } if (k < 0x10000) g_files[k] = {q, n}; else if (k == 0x30000) for (uint32_t j = 0; j + 8 <= n; j += 8) { uint32_t a, b; memcpy(&a, q + j, 4); memcpy(&b, q + j + 4, 4); g_faces[a] = b; }
        else if (k == 0x30001) { g_joins.resize(n / sizeof(Join)); memcpy(g_joins.data(), q, g_joins.size() * sizeof(Join)); } else if (k == 0x30002) for (uint32_t j = 0; j + 1 < n; j += 2) g_second[q[j]] = q[j + 1];
        else if (k >= 0x20000) g_sheets[k - 0x20000] = {q, n}; else if (n > 8) g_texts[k - 0x10000] = {q, n}; q += n; }
    g_close = (void(*)(int))(g_base + kClose); g_alloc = (void*(*)(size_t))(g_base + kAlloc);
    if (bad) { Log("%u places are not as expected: nothing changed", bad); return; }   // all or nothing
    g_ealloc = (void*(*)(size_t, void*, size_t))(g_base + kEAlloc); g_efree = (void(*)(void*, void*, size_t))(g_base + kEFree);
    void* keepRead = nullptr;  // two callers of the file reader count on r8
    if (MH_Initialize() != MH_OK || (g_enh ? !(keepRead = Keep((void*)MyERead)) || MH_CreateHook(g_base + kERead, keepRead, (void**)&g_eread) != MH_OK || MH_CreateHook(g_base + kEBind, (void*)MyBind, (void**)&g_bind) != MH_OK
        || MH_CreateHook(g_base + kSheetLoad, (void*)MySheetLoad, (void**)&g_sheetLoad) != MH_OK || MH_CreateHook(g_base + kSheetRead, (void*)MySheetRead, (void**)&g_sheetRead) != MH_OK
        || MH_CreateHook(g_base + kFace, (void*)MyFace, (void**)&g_face) != MH_OK || MH_CreateHook(g_base + kPacks, (void*)MyPacks, (void**)&g_packs) != MH_OK || !ExtraHooks()
        : MH_CreateHook(g_base + kRead, (void*)MyRead, (void**)&g_read) != MH_OK || MH_CreateHook(g_base + kText, (void*)MyText, (void**)&g_text) != MH_OK)
        || MH_EnableHook(MH_ALL_HOOKS) != MH_OK) { Log("could not hook the game: nothing changed"); return; }
    for (auto& e : E) { DWORD o; if (!VirtualProtect(g_base + e.at, e.n, PAGE_EXECUTE_READWRITE, &o)) { Log("could not write at %x", e.at); continue; } memcpy(g_base + e.at, e.a + e.n, e.n); VirtualProtect(g_base + e.at, e.n, o, &o); }
    Log("FFT 1.3 ready: %u edits, %u files, %u texts, %u drawings, %u portraits", (unsigned)E.size(), (unsigned)g_files.size(), (unsigned)g_texts.size(), (unsigned)g_sheets.size(), (unsigned)g_faces.size());
}
#ifndef FT13_TEST
BOOL APIENTRY DllMain(HMODULE m, DWORD why, LPVOID) { if (why == DLL_PROCESS_ATTACH) { DisableThreadLibraryCalls(m); Start(GetModuleHandleW(nullptr)); } return TRUE; }
#endif
