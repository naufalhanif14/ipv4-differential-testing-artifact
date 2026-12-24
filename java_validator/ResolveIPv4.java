
import java.net.Inet4Address;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;

public class ResolveIPv4 {
    public static void main(String[] args) throws Exception {
        String content = Files.readString(Path.of(args[0]), StandardCharsets.UTF_8);
        String[] lines = content.split("\n");
        StringBuilder sb = new StringBuilder("{");
        boolean first = true;
        for (String raw : lines) {
            String t = raw.trim();
            if (t.startsWith("\"")) {
                int end = t.lastIndexOf('"');
                if (end > 0) {
                    String s = t.substring(1, end);
                    String res;
                    try {
                        Inet4Address addr = Inet4Address.ofLiteral(s);
                        res = addr.getHostAddress();
                    } catch (Exception e) {
                        res = "REJECTED";
                    }
                    if (!first) sb.append(",");
                    first = false;
                    sb.append("\"").append(s).append("\":\"").append(res).append("\"");
                }
            }
        }
        sb.append("}");
        System.out.print(sb.toString());
    }
}
