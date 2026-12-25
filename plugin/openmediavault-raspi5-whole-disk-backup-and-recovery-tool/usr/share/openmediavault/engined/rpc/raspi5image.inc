<?php
/**
 * openmediavault-raspi5-whole-disk-backup-and-recovery-tool
 * System images and disk health for openmediavault on a Raspberry Pi 5.
 *
 * SPDX-License-Identifier: MIT
 * Copyright (c) 2026 midians
 */
require_once("openmediavault/globals.inc");
require_once("openmediavault/functions.inc");

class OMVRpcServiceRaspi5Image extends \OMV\Rpc\ServiceAbstract
{
    const IMAGE_TOOL = "/usr/sbin/raspi5-omv-image";
    const HEALTH_TOOL = "/usr/sbin/raspi5-omv-health";
    const IMAGE_GLOB = "/srv/dev-disk-by-uuid-*/system-images/*.img.zst";

    public function getName()
    {
        return "Raspi5Image";
    }

    public function initialize()
    {
        $this->registerMethod("getList");
        $this->registerMethod("create");
        $this->registerMethod("verify");
        $this->registerMethod("copy");
        $this->registerMethod("delete");
        $this->registerMethod("health");
    }

    /** Full path of a listed image, or an exception. Only images in the known folders are accepted. */
    private function findImage($name)
    {
        foreach (glob(self::IMAGE_GLOB) as $path) {
            if (basename($path) === $name) {
                return $path;
            }
        }
        throw new \OMV\Exception("No such image: %s", $name);
    }

    private function infoValue($infoFile, $key)
    {
        if (!is_readable($infoFile)) {
            return "";
        }
        foreach (file($infoFile, FILE_IGNORE_NEW_LINES) as $line) {
            if (strpos($line, $key . "=") === 0) {
                return substr($line, strlen($key) + 1);
            }
        }
        return "";
    }

    public function getList($params, $context)
    {
        $this->validateMethodContext($context, ["role" => OMV_ROLE_ADMINISTRATOR]);
        $this->validateMethodParams($params, "rpc.common.getlist");
        $result = [];
        foreach (glob(self::IMAGE_GLOB) as $path) {
            $info = preg_replace('/\.img\.zst$/', ".info", $path);
            $bytes = filesize($path);
            $result[] = [
                "name" => basename($path),
                "created" => date("Y-m-d H:i", filemtime($path)),
                "size" => sprintf("%.1f GB", $bytes / 1000000000),
                "bytes" => $bytes,
                "plexthumbs" => ($this->infoValue($info, "plex_thumbs") === "yes"),
                "omv" => $this->infoValue($info, "omv"),
                "dir" => dirname($path)
            ];
        }
        return $this->applyFilter($result, $params['start'], $params['limit'],
            $params['sortfield'], $params['sortdir']);
    }

    private function runBg(array $args)
    {
        return $this->execBgProc(function ($bgStatusFilename, $bgOutputFilename) use ($args) {
            // Process does not quote its arguments, so quote each one here.
            $cmd = new \OMV\System\Process(array_map("escapeshellarg", $args));
            $cmd->setRedirect2to1();
            $exitStatus = $this->exec($cmd, $output, $bgOutputFilename);
            // raspi5-omv-health uses exit code 1 for warnings and 2 for problems: show its report, do not fail.
            if (0 !== $exitStatus && $args[0] !== self::HEALTH_TOOL) {
                throw new \OMV\ExecException($cmd, $output, $exitStatus);
            }
            return $output;
        });
    }

    public function create($params, $context)
    {
        $this->validateMethodContext($context, ["role" => OMV_ROLE_ADMINISTRATOR]);
        return $this->runBg([self::IMAGE_TOOL, "create"]);
    }

    public function verify($params, $context)
    {
        $this->validateMethodContext($context, ["role" => OMV_ROLE_ADMINISTRATOR]);
        $this->validateMethodParams($params, "rpc.raspi5image.name");
        return $this->runBg([self::IMAGE_TOOL, "verify", $this->findImage($params['name'])]);
    }

    /** Copy an image to a shared folder, readable only by the chosen user. */
    public function copy($params, $context)
    {
        $this->validateMethodContext($context, ["role" => OMV_ROLE_ADMINISTRATOR]);
        $this->validateMethodParams($params, "rpc.raspi5image.copy");
        $folder = \OMV\Rpc\Rpc::call("ShareMgmt", "getPath",
            ["uuid" => $params['sharedfolderref']], $context);
        return $this->runBg([self::IMAGE_TOOL, "copy", $this->findImage($params['name']), $folder, $params['user']]);
    }

    public function delete($params, $context)
    {
        $this->validateMethodContext($context, ["role" => OMV_ROLE_ADMINISTRATOR]);
        $this->validateMethodParams($params, "rpc.raspi5image.name");
        $path = $this->findImage($params['name']);
        $info = preg_replace('/\.img\.zst$/', ".info", $path);
        if (!unlink($path)) {
            throw new \OMV\Exception("Could not delete %s", $path);
        }
        if (file_exists($info)) {
            unlink($info);
        }
    }

    public function health($params, $context)
    {
        $this->validateMethodContext($context, ["role" => OMV_ROLE_ADMINISTRATOR]);
        $this->validateMethodParams($params, "rpc.raspi5image.health");
        $args = [self::HEALTH_TOOL];
        if ($params['mode'] !== "status") {
            $args[] = $params['mode'];
        }
        return $this->runBg($args);
    }
}
