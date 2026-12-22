package com.modleve;

import android.util.Base64;

import java.io.File;
import java.io.IOException;
import java.security.KeyFactory;
import java.security.MessageDigest;
import java.security.Signature;
import java.security.spec.X509EncodedKeySpec;

/** Baixa versoes novas do mod. So aceita arquivo assinado com a chave do Mod Leve. */
final class Updater {
    static final String KEY = "MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAlhPo/KeLIs+FRFGaUFVs2OD99uPc+MTjP6+Qz6CK1BPDNU/z21WLlKVPsoMIFtkuTEGsZ+t786al+MQWooiA1SDYxTTfIkHx9da9V4J8Kvnha1M+ft1wAH9OgZe1s+lY07rOGlzJCsaoYhRY0sxT0ALynxKL0TOMfa7eyCEoi25hXT533X6RP6cweIMe9OyLesqcP4r2kz+MFqsuY5j0Dl8Fdu28jWd608oTPvGb+bZ7dWsG9OEobFCusmtQKi/MnErAENNnuU7+nGPAk1bNs/4RS7r27dMC2bhELzJ9Kt+9P1lZuzAJ1A+mADTmMC9X75cUM8Qj/PXF+lucb/85oQIDAQAB";
    static String site = "https://raw.githubusercontent.com/Gabrielbatman266/Mod-leve/main/update/";

    /** latest.txt: versao, tamanho, sha256, versionCode do jogo, assinatura das 4 linhas, novidade. */
    static String run(File dir, int mine, int game) throws Exception {
        String[] l = new String(Menu.fetch(site + "latest.txt", 8192), "UTF-8").split("\n", -1);
        if (l.length < 6) throw new IOException("formato");
        byte[] signed = (l[0] + "\n" + l[1] + "\n" + l[2] + "\n" + l[3] + "\n").getBytes("UTF-8");
        if (!verify(signed, Base64.decode(l[4], Base64.DEFAULT))) throw new IOException("assinatura");
        int v = Integer.parseInt(l[0]), size = Integer.parseInt(l[1]);
        if (v <= mine || Integer.parseInt(l[3]) != game || v == number(new File(dir, "active")) || v == number(new File(dir, "bad"))) return null;
        byte[] so = Menu.fetch(site + "libmodleve.so", 8 << 20);
        if (so.length != size || !sha(so).equals(l[2])) throw new IOException("arquivo");
        dir.mkdirs();
        int old = number(new File(dir, "active"));
        File f = new File(dir, "libmod-" + v + ".so");
        if (f.exists() && !f.delete()) throw new IOException("limpar");
        Menu.save(f, so);
        f.setReadOnly();
        Menu.save(new File(dir, "tries"), "0\n".getBytes("UTF-8"));
        Menu.save(new File(dir, "active"), (v + "\n").getBytes("UTF-8"));
        for (File o : dir.listFiles()) {                                   // guarda so a atual e a anterior
            String n = o.getName();
            if (n.startsWith("libmod-") && !n.equals("libmod-" + v + ".so") && !n.equals("libmod-" + old + ".so")) o.delete();
        }
        return "Mod Leve " + v + " está pronto. " + l[5];
    }

    static String sha(byte[] data) throws java.security.GeneralSecurityException {
        StringBuilder h = new StringBuilder();
        for (byte b : MessageDigest.getInstance("SHA-256").digest(data)) h.append(String.format("%02x", b));
        return h.toString();
    }

    static boolean verify(byte[] data, byte[] sig) throws Exception {
        Signature s = Signature.getInstance("SHA256withRSA");
        s.initVerify(KeyFactory.getInstance("RSA").generatePublic(new X509EncodedKeySpec(Base64.decode(KEY, Base64.DEFAULT))));
        s.update(data);
        return s.verify(sig);
    }

    static int number(File f) {
        try (java.util.Scanner s = new java.util.Scanner(f)) { return s.hasNextInt() ? s.nextInt() : 0; }
        catch (IOException e) { return 0; }
    }
}
