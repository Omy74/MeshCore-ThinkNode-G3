#pragma once

// Interfaccia web per ThinkNode G3 (Wi-Fi + HTTP). Implementazione in G3Web.cpp.
// Volutamente minimale: nessuna dipendenza da MeshCore, cosi' le librerie web
// restano confinate in un solo file.

#include <stdint.h>
#include <stddef.h>

// Ritorna la password admin corrente del repeater.
typedef const char* (*G3WebPasswordFn)();
// Esegue un comando CLI del repeater (come dalla console seriale).
// sender_timestamp = 0 solo per i comandi di sola lettura scelti dal firmware;
// i comandi che arrivano dalla pagina web usano sempre un valore diverso da 0.
typedef void (*G3WebExecFn)(uint32_t sender_timestamp, char* command, char* reply);

void g3web_start(G3WebPasswordFn password, G3WebExecFn exec);
void g3web_poll();
// Memorizza il nome di un nodo (primi 4 byte della chiave pubblica) per mostrarlo tra i vicini.
void g3web_note_name(const uint8_t* pubkey, const char* name);

// ---- Room Server: pagina dei messaggi su una porta dedicata (solo con G3WEB_ROOM) ----
// get: riempie il messaggio nello slot i (timestamp, primi 4 byte della chiave dell'autore, testo); ritorna 1 se lo slot e' occupato.
typedef int (*G3MsgGetFn)(int i, uint32_t* ts, uint8_t* author4, char* text, size_t text_size);
// post: pubblica un messaggio a nome della stanza; ritorna true se accettato.
typedef bool (*G3MsgPostFn)(const char* text);
void g3web_msgs_start(uint16_t port, const char* default_pw, G3MsgGetFn get, G3MsgPostFn post, int slots, const uint8_t* self_pub);
