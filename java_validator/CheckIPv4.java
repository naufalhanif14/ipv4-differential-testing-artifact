import java.net.Inet4Address;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

public class CheckIPv4 {
    public static void main(String[] args) throws Exception {
        String content = Files.readString(Path.of(args[0]), StandardCharsets.UTF_8);
        List<String> items = parseJsonStringArray(content);
        StringBuilder sb = new StringBuilder("[");
        for (int i = 0; i < items.size(); i++) {
            if (i > 0) sb.append(",");
            boolean ok = false;
            try {
                Inet4Address.ofLiteral(items.get(i));
                ok = true;
            } catch (Exception ignored) {
                ok = false;
            }
            sb.append(ok ? "true" : "false");
        }
        sb.append("]");
        System.out.print(sb.toString());
    }

    private static List<String> parseJsonStringArray(String s) {
        List<String> out = new ArrayList<>();
        int i = 0;
        int n = s.length();
        while (i < n && s.charAt(i) != '[') i++;
        i++;
        while (i < n) {
            while (i < n && Character.isWhitespace(s.charAt(i))) i++;
            if (i < n && s.charAt(i) == ']') break;
            if (i < n && s.charAt(i) == '"') {
                i++;
                StringBuilder buf = new StringBuilder();
                while (i < n) {
                    char c = s.charAt(i++);
                    if (c == '"') break;
                    if (c == '\\' && i < n) {
                        char e = s.charAt(i++);
                        switch (e) {
                            case '"' -> buf.append('"');
                            case '\\' -> buf.append('\\');
                            case '/' -> buf.append('/');
                            case 'b' -> buf.append('\b');
                            case 'f' -> buf.append('\f');
                            case 'n' -> buf.append('\n');
                            case 'r' -> buf.append('\r');
                            case 't' -> buf.append('\t');
                            case 'u' -> {
                                String hex = s.substring(i, i + 4);
                                buf.append((char) Integer.parseInt(hex, 16));
                                i += 4;
                            }
                            default -> buf.append(e);
                        }
                    } else {
                        buf.append(c);
                    }
                }
                out.add(buf.toString());
            }
            while (i < n && s.charAt(i) != ',' && s.charAt(i) != ']') i++;
            if (i < n && s.charAt(i) == ',') i++;
        }
        return out;
    }
}
