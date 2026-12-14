import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import java.io.*;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.LocalDateTime;
import java.util.regex.*;

public class EcoTrackServer {
    private static double number(String json, String key) {
        Matcher m = Pattern.compile("\"" + key + "\"\\s*:\\s*(-?\\d+(?:\\.\\d+)?)").matcher(json);
        if (!m.find()) throw new IllegalArgumentException("Missing field: " + key);
        double value = Double.parseDouble(m.group(1));
        if (!Double.isFinite(value) || value < 0) throw new IllegalArgumentException("Invalid value: " + key);
        return value;
    }

    private static void send(HttpExchange ex, int status, String body, String type) throws IOException {
        byte[] bytes = body.getBytes(StandardCharsets.UTF_8);
        ex.getResponseHeaders().set("Content-Type", type + "; charset=UTF-8");
        ex.getResponseHeaders().set("Access-Control-Allow-Origin", "*");
        ex.sendResponseHeaders(status, bytes.length);
        try (OutputStream out = ex.getResponseBody()) { out.write(bytes); }
    }

    public static void main(String[] args) throws Exception {
        HttpServer server = HttpServer.create(new InetSocketAddress(8080), 0);
        Path root = Paths.get(".").toAbsolutePath().normalize();

        server.createContext("/api/calculate", ex -> {
            if ("OPTIONS".equalsIgnoreCase(ex.getRequestMethod())) {
                ex.getResponseHeaders().set("Access-Control-Allow-Methods", "POST, OPTIONS");
                ex.getResponseHeaders().set("Access-Control-Allow-Headers", "Content-Type");
                send(ex, 204, "", "text/plain"); return;
            }
            if (!"POST".equalsIgnoreCase(ex.getRequestMethod())) {
                send(ex, 405, "{\"error\":\"Use POST\"}", "application/json"); return;
            }
            try {
                String body = new String(ex.getRequestBody().readAllBytes(), StandardCharsets.UTF_8);
                double fans=number(body,"fans"), fanWatts=number(body,"fanWatts");
                double lights=number(body,"lights"), lightWatts=number(body,"lightWatts");
                double acs=number(body,"acs"), acWatts=number(body,"acWatts");
                double tvs=number(body,"tvs"), tvWatts=number(body,"tvWatts");
                double hours=number(body,"hours"), rate=number(body,"rate");
                if (hours > 24 || fans>100 || lights>100 || acs>20 || tvs>20)
                    throw new IllegalArgumentException("Please check quantities and daily hours.");
                double watts=fans*fanWatts+lights*lightWatts+acs*acWatts+tvs*tvWatts;
                double kwh=watts*hours*30/1000.0, bill=kwh*rate, co2=kwh*0.7;
                String level=kwh<100?"Green starter":kwh<250?"Eco explorer":kwh<450?"Energy mindful":"Power saver challenge";
                String csv=String.format(java.util.Locale.US,"%s,%.2f,%.2f,%.2f%n",LocalDateTime.now(),kwh,bill,co2);
                Path history=root.resolve("ecotrack_history.csv");
                if (!Files.exists(history) || Files.size(history)==0)
                    Files.writeString(history,"timestamp,kwh,bill_inr,co2_kg\n",StandardCharsets.UTF_8,StandardOpenOption.CREATE,StandardOpenOption.APPEND);
                Files.writeString(history,csv,StandardCharsets.UTF_8,StandardOpenOption.APPEND);
                String response=String.format(java.util.Locale.US,
                    "{\"kwh\":%.2f,\"bill\":%.2f,\"co2\":%.2f,\"level\":\"%s\"}",kwh,bill,co2,level);
                send(ex,200,response,"application/json");
            } catch (Exception e) {
                send(ex,400,"{\"error\":\"Invalid input. Please check your values.\"}","application/json");
            }
        });

        server.createContext("/", ex -> {
            String path=ex.getRequestURI().getPath();
            if (path.equals("/")) path="/index.html";
            Path file=root.resolve("." + path).normalize();
            if (!file.startsWith(root) || !Files.exists(file) || Files.isDirectory(file)) {
                send(ex,404,"Not found","text/plain"); return;
            }
            String name=file.getFileName().toString();
            String type=name.endsWith(".css")?"text/css":name.endsWith(".js")?"application/javascript":"text/html";
            send(ex,200,Files.readString(file,StandardCharsets.UTF_8),type);
        });
        server.start();
        System.out.println("EcoTrack running at http://localhost:8080");
    }

}
