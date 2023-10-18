#define FASTLED_ESP32_I2S

#include <Arduino.h>
#include <WiFi.h>
#include <FastLED.h>
#include <math.h>

#define SOLID 0
#define SCROLL 1
#define TWINKLE 2

#define ROOM_COUNT 6
#define COLOR_COUNT 6

#define LEDS_A_LENGTH 500
#define LEDS_B_LENGTH 400

#define TWINKLE_LENGTH 200

CRGB leds_a[LEDS_A_LENGTH];
CRGB leds_b[LEDS_B_LENGTH];

const char* ssid = "***REMOVED***";
const char* password = "***REMOVED***";
WiFiClient client;

float twinkle_pos[TWINKLE_LENGTH];
float twinkle_vel[TWINKLE_LENGTH];

int rooms_len[ROOM_COUNT] = {200, 100, 200, 100, 200, 100};

byte pattern_type[ROOM_COUNT];
byte pattern_rgb[ROOM_COUNT][COLOR_COUNT][3];
int pattern_len[ROOM_COUNT][COLOR_COUNT];
int pattern_total[ROOM_COUNT];
int pattern_vel[ROOM_COUNT];

byte color, room, type, count, color_index, red, green, blue, red_base, green_base, blue_base, red_diff, green_diff, blue_diff;
int i, led, len, room_offset, pos, pattern_index, color_next;
double elapsed, diff, twinkle_rand;

void setup() {
    Serial.begin(115200);

    WiFi.begin(ssid, password);
    while (WiFi.status() != WL_CONNECTED){
        delay(500);
        Serial.println("...");
    }

    Serial.print("WiFi connected with IP:");
    Serial.println(WiFi.localIP());

    for (i = 0; i < TWINKLE_LENGTH; i++)
    {
        twinkle_pos[i] = random(10000) / 10000;
        twinkle_vel[i] = random(10000) / 10000;
    }

    for (i = 0; i < LEDS_A_LENGTH; i++)
    {
        leds_a[i] = CRGB(255, 0, 0);
    }

    for (i = 0; i < LEDS_B_LENGTH; i++)
    {
        leds_b[i] = CRGB(0, 255, 0);
    }

    FastLED.addLeds<WS2812B, 4, RGB>(leds_a, LEDS_A_LENGTH);
    FastLED.addLeds<WS2812B, 27, RGB>(leds_b, LEDS_B_LENGTH);
    FastLED.show();
}

void loop() {
    if (!client.connected()) {
        client.connect(IPAddress('192.168.86.41'), 6002);
    }

    while (client.available()) {
        room = client.read();
        pattern_type[room] = client.read();
        if(pattern_type[room] == SCROLL){
            count = client.read();
            pattern_total[room] = 0;
            for(i=0; i<COLOR_COUNT; i++){
                pattern_len[room][i] = 0;
            }
            for(i=0; i<count; i++){
                pattern_rgb[room][i][0] = client.read();
                pattern_rgb[room][i][1] = client.read();
                pattern_rgb[room][i][2] = client.read();
                pattern_len[room][i] = client.read() * 256 + client.read();
                pattern_total[room] += pattern_len[room][i];
            }
            pattern_vel[room] = client.read() * 256 + client.read();
        }else if(pattern_type[room] == TWINKLE){
            count = client.read();
            for(i=0; i<COLOR_COUNT; i++){
                pattern_len[room][i] = 0;
            }
            for(i=0; i<count; i++){
                pattern_rgb[room][i][0] = client.read();
                pattern_rgb[room][i][1] = client.read();
                pattern_rgb[room][i][2] = client.read();
                pattern_len[room][i] = client.read() * 256 + client.read();
            }
            pattern_vel[room] = client.read() * 256 + client.read();
        }
        Serial.print(room);
        client.print(2);
    }
    elapsed = millis() / 1000;

    led = LEDS_A_LENGTH - 1;
    room = 0;
    room_offset = 0;
    
    while(room < ROOM_COUNT){
        if(pattern_type[room] == SCROLL){
            pos = (int)round(pattern_vel[room] * elapsed) % pattern_total[room];
            pattern_index = (room_offset - pos + pattern_total[room]) % pattern_total[room];
            color_index = 0;
            color_next = pattern_len[room][color_index];
            for (i = 0; i < rooms_len[room]; i++)
            {
                while(pattern_index >= color_next){
                    color_index++;
                    color_next += pattern_len[room][color_index];
                    if(color_index == COLOR_COUNT){
                        color_index = 0;
                        color_next = pattern_len[room][color_index];
                    }
                }
                if(room < 3){
                    leds_a[led] = CRGB(pattern_rgb[room][color_index][0], pattern_rgb[room][color_index][1], pattern_rgb[room][color_index][2]);
                    led--;
                }else{
                    leds_b[led] = CRGB(pattern_rgb[room][color_index][0], pattern_rgb[room][color_index][1], pattern_rgb[room][color_index][2]);
                    led++;
                }
                pattern_index = (pattern_index + 1) % pattern_total[room];
            }
            room_offset += rooms_len[room];
        }else if(pattern_type[room] == TWINKLE){
            red_diff = pattern_rgb[room][0][0] - pattern_rgb[room][1][0];
            red_base = pattern_rgb[room][1][0];
            green_diff = pattern_rgb[room][0][1] - pattern_rgb[room][1][1];
            green_base = pattern_rgb[room][1][1];
            blue_diff = pattern_rgb[room][0][2] - pattern_rgb[room][1][2];
            blue_base = pattern_rgb[room][1][2];
            for (i = 0; i < rooms_len[room]; i++)
            {
                twinkle_rand = (sin(twinkle_pos[i % TWINKLE_LENGTH] + twinkle_vel[i % TWINKLE_LENGTH] * elapsed) + 1) / 2;

                red = red_base + (int)round(twinkle_rand * red_diff);
                green = green_base + (int)round(twinkle_rand * green_diff);
                blue = blue_base + (int)round(twinkle_rand * blue_diff);
                if(room < 3){
                    leds_a[led] = CRGB(red, green, blue);
                    led--;
                }else{
                    leds_b[led] = CRGB(red, green, blue);
                    led++;
                }
            }
        }
        room++;
        if(room == 3){
            led = 0;
        }
    }    
    
    // FastLED.show();
}
